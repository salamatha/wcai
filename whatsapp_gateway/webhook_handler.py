"""
Webhook handler that uses database configuration instead of environment variables.
"""

import logging
from typing import Any, Optional
from sqlalchemy.orm import Session
import httpx

from models import WhatsAppMessage
from langflow_client import LangflowClient
from whatsapp_client import WhatsAppClient
from db_models import Channel, ChannelFlowMapping, Flow

logger = logging.getLogger(__name__)


class WebhookProcessingError(Exception):
    """Custom exception for webhook processing errors."""
    pass


async def process_whatsapp_message_from_db(
    message: WhatsAppMessage,
    metadata: Any,
    db: Session
):
    """
    Process a WhatsApp message using database configuration.
    
    Steps:
    1. Parse incoming payload to extract phone_number_id, user message, and user id
    2. Look up Channel by type='whatsapp' and config.phone_number_id
    3. Find default ChannelFlowMapping for that Channel
    4. Load the Flow referenced by the mapping
    5. Call Langflow API with Flow's langflow_base_url and langflow_flow_id
    6. Extract response and send back to WhatsApp using Channel config credentials
    
    Args:
        message: The WhatsApp message object
        metadata: Metadata from the webhook (contains phone_number_id, etc.)
        db: Database session
    """
    channel = None
    user_id = None
    
    try:
        # Step 1: Parse incoming payload
        # Extract user message text
        user_text = message.text.body if message.text else None
        
        if not user_text:
            logger.warning(f"Received non-text message (type: {message.type}), skipping")
            return

        # Extract user ID (WhatsApp number) from 'from' field
        user_id = message.from_
        
        # Extract phone_number_id from metadata
        phone_number_id = None
        if metadata:
            phone_number_id = metadata.phone_number_id
        
        if not phone_number_id:
            logger.error("phone_number_id not found in webhook metadata")
            raise WebhookProcessingError("phone_number_id missing from webhook payload")
        
        logger.info(f"Processing message from user {user_id} via phone_number_id {phone_number_id}: {user_text}")

        # Step 2: Look up Channel by type='whatsapp' and config.phone_number_id
        channels = db.query(Channel).filter(
            Channel.type == "whatsapp",
            Channel.is_active == True
        ).all()
        
        channel = None
        for ch in channels:
            if ch.config and ch.config.get("phone_number_id") == phone_number_id:
                channel = ch
                break
        
        if not channel:
            error_msg = f"No active WhatsApp channel found for phone_number_id: {phone_number_id}"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)

        logger.info(f"Found channel: {channel.name} (ID: {channel.id})")

        # Step 3: Look up default mapping
        mapping = db.query(ChannelFlowMapping).filter(
            ChannelFlowMapping.channel_id == channel.id,
            ChannelFlowMapping.is_active == True,
            ChannelFlowMapping.trigger_type == "default"
        ).order_by(ChannelFlowMapping.priority.desc()).first()

        if not mapping:
            error_msg = f"No default flow mapping found for channel: {channel.name} (ID: {channel.id})"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)

        logger.info(f"Found mapping: channel_id={mapping.channel_id}, flow_id={mapping.flow_id}, trigger_type={mapping.trigger_type}")

        # Step 4: Load the Flow
        flow = db.query(Flow).filter(
            Flow.id == mapping.flow_id,
            Flow.is_active == True
        ).first()

        if not flow:
            error_msg = f"Flow {mapping.flow_id} not found or inactive"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)

        logger.info(f"Using flow: {flow.name} (Langflow Flow ID: {flow.langflow_flow_id}, Base URL: {flow.langflow_base_url})")

        # Step 5: Call Langflow API
        # POST {Flow.langflow_base_url}/api/v1/run/{Flow.langflow_flow_id}
        langflow_url = f"{flow.langflow_base_url.rstrip('/')}/api/v1/run/{flow.langflow_flow_id}?stream=false"
        
        # Prepare payload exactly as specified
        langflow_payload = {
            "input_value": user_text,
            "output_type": "chat",
            "input_type": "chat",
            "session_id": user_id
        }
        
        # Prepare headers
        headers = {
            "Content-Type": "application/json",
        }
        
        # Add API key if available (from channel config or flow config)
        api_key = channel.config.get("langflow_api_key", "")
        if api_key:
            headers["x-api-key"] = api_key
        
        logger.info(f"Calling Langflow API: {langflow_url}")
        logger.debug(f"Langflow payload: {langflow_payload}")
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    langflow_url,
                    json=langflow_payload,
                    headers=headers
                )
                response.raise_for_status()
                
                langflow_response = response.json()
                logger.info(f"Langflow API returned successfully. Status: {response.status_code}")
                
        except httpx.HTTPStatusError as e:
            error_msg = f"Langflow API returned error status {e.response.status_code}: {e.response.text}"
            logger.error(error_msg)
            raise WebhookProcessingError(f"Langflow API error: {error_msg}")
        except httpx.RequestError as e:
            error_msg = f"Request to Langflow API failed: {str(e)}"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error calling Langflow API: {str(e)}"
            logger.error(error_msg, exc_info=True)
            raise WebhookProcessingError(error_msg)

        # Step 6: Parse Langflow response and extract assistant's reply text
        langflow_client = LangflowClient(
            base_url=flow.langflow_base_url,
            flow_id=flow.langflow_flow_id,
            api_key=api_key
        )
        
        langflow_output = langflow_client.extract_response(langflow_response)
        
        logger.info(f"Extracted response from Langflow: {langflow_output}")
        
        if not langflow_output:
            logger.warning("No response extracted from Langflow output")
            langflow_output = "I'm sorry, I couldn't generate a response. Please try again."

        # Step 7: Send response back to WhatsApp using Channel config credentials
        access_token = channel.config.get("access_token")
        channel_phone_number_id = channel.config.get("phone_number_id")
        
        if not access_token:
            error_msg = "access_token not found in channel config"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)
        
        if not channel_phone_number_id:
            error_msg = "phone_number_id not found in channel config"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)
        
        whatsapp_client = WhatsAppClient(
            access_token=access_token,
            phone_number_id=channel_phone_number_id
        )

        # Build WhatsApp message payload
        whatsapp_payload = whatsapp_client.build_message(
            to=user_id,
            message=langflow_output,
        )

        # Send response back to WhatsApp
        logger.info(f"Sending response to WhatsApp user {user_id}")
        try:
            await whatsapp_client.send_message(whatsapp_payload)
            logger.info(f"Successfully sent response to WhatsApp user {user_id}")
        except httpx.HTTPStatusError as e:
            error_msg = f"WhatsApp API returned error status {e.response.status_code}: {e.response.text}"
            logger.error(error_msg)
            raise WebhookProcessingError(f"WhatsApp send error: {error_msg}")
        except httpx.RequestError as e:
            error_msg = f"Request to WhatsApp API failed: {str(e)}"
            logger.error(error_msg)
            raise WebhookProcessingError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error sending to WhatsApp API: {str(e)}"
            logger.error(error_msg, exc_info=True)
            raise WebhookProcessingError(error_msg)

    except WebhookProcessingError as e:
        # Re-raise our custom errors (already logged)
        logger.error(f"Webhook processing error: {e}")
        # Try to send error message to user if we have channel config
        await _send_error_message_to_user(user_id, channel, str(e))
        raise
        
    except Exception as e:
        # Catch any unexpected errors
        logger.error(f"Unexpected error processing message: {e}", exc_info=True)
        await _send_error_message_to_user(user_id, channel, "An unexpected error occurred")
        raise


async def _send_error_message_to_user(user_id: Optional[str], channel: Optional[Channel], error_detail: str):
    """
    Attempt to send an error message to the user via WhatsApp.
    
    Args:
        user_id: WhatsApp user ID
        channel: Channel object (if available)
        error_detail: Error detail message (for logging only, not sent to user)
    """
    if not user_id or not channel:
        logger.warning("Cannot send error message: missing user_id or channel")
        return
    
    try:
        access_token = channel.config.get("access_token")
        phone_number_id = channel.config.get("phone_number_id")
        
        if not access_token or not phone_number_id:
            logger.warning("Cannot send error message: missing credentials in channel config")
            return
        
        whatsapp_client = WhatsAppClient(
            access_token=access_token,
            phone_number_id=phone_number_id
        )
        
        error_payload = whatsapp_client.build_message(
            to=user_id,
            message="Sorry, I encountered an error processing your message. Please try again later.",
        )
        
        await whatsapp_client.send_message(error_payload)
        logger.info(f"Sent error message to user {user_id}")
        
    except Exception as send_error:
        logger.error(f"Failed to send error message to user: {send_error}")


def get_verify_token_from_db(phone_number_id: Optional[str] = None, db: Session = None) -> str:
    """
    Get verify token from database for a specific phone_number_id.
    Falls back to environment variable if not found in DB.
    """
    import os
    
    if db and phone_number_id:
        channel = db.query(Channel).filter(
            Channel.type == "whatsapp",
            Channel.is_active == True
        ).first()
        
        if channel:
            verify_token = channel.config.get("verify_token")
            if verify_token:
                return verify_token
    
    # Fallback to environment variable
    return os.getenv("WA_VERIFY_TOKEN", "")

