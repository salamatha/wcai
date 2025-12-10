"""
WhatsApp Cloud API Client

Handles sending messages to WhatsApp Cloud API.
"""

import json
import logging
from typing import Any, Dict, Optional

import httpx

logger = logging.getLogger(__name__)


class WhatsAppClient:
    """Client for interacting with WhatsApp Cloud API."""

    def __init__(self, access_token: str, phone_number_id: str):
        """
        Initialize WhatsApp client.
        
        Args:
            access_token: WhatsApp Cloud API access token
            phone_number_id: WhatsApp Business Phone Number ID
        """
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.base_url = "https://graph.facebook.com/v21.0"
        self.client = httpx.AsyncClient(timeout=30.0)

    def build_message(
        self,
        to: str,
        message: str | Dict[str, Any],
        message_type: str = "text",
    ) -> Dict[str, Any]:
        """
        Build a WhatsApp message payload.
        
        This method can handle both plain text messages and structured messages
        (like templates). If message is a dict, it's assumed to be a structured
        message and will be used as-is (after validation).
        
        Args:
            to: Recipient WhatsApp number (with country code, no +)
            message: Either a plain text string or a dict with message structure
            message_type: Type of message ("text" or "template")
            
        Returns:
            WhatsApp API message payload
        """
        # If message is already a dict (structured message), use it
        if isinstance(message, dict):
            # Check if it's a template message
            if message.get("type") == "template":
                return self._build_template_message(to, message)
            # Otherwise, assume it's already a valid WhatsApp payload
            return message

        # Handle plain text message
        if message_type == "text":
            return {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": to,
                "type": "text",
                "text": {
                    "preview_url": False,
                    "body": message,
                },
            }
        else:
            raise ValueError(f"Unsupported message type: {message_type}")

    def _build_template_message(self, to: str, template_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build a WhatsApp template message payload.
        
        Expected template_data structure:
        {
            "type": "template",
            "template_name": "order_update_v1",
            "params": ["Salamath", "12345", "Shipped"]
        }
        
        Args:
            to: Recipient WhatsApp number
            template_data: Template message data
            
        Returns:
            WhatsApp API template message payload
        """
        template_name = template_data.get("template_name")
        params = template_data.get("params", [])
        language_code = template_data.get("language_code", "en_US")

        if not template_name:
            raise ValueError("template_name is required for template messages")

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code,
                },
            },
        }

        # Add parameters if provided
        if params:
            components = []
            # WhatsApp templates can have body parameters
            if len(params) > 0:
                body_params = [
                    {"type": "text", "text": str(param)} for param in params
                ]
                components.append({
                    "type": "body",
                    "parameters": body_params,
                })
            
            if components:
                payload["template"]["components"] = components

        return payload

    async def send_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send a message via WhatsApp Cloud API.
        
        Args:
            payload: WhatsApp API message payload
            
        Returns:
            Response from WhatsApp API
            
        Raises:
            httpx.HTTPError: If the API call fails
        """
        url = f"{self.base_url}/{self.phone_number_id}/messages"

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

        logger.info(f"Sending message to WhatsApp API: {url}")
        logger.debug(f"Payload: {json.dumps(payload, indent=2)}")

        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"WhatsApp API response: {result}")
            
            return result

        except httpx.HTTPStatusError as e:
            logger.error(f"WhatsApp API returned error status: {e.response.status_code}")
            logger.error(f"Response: {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Request to WhatsApp API failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error calling WhatsApp API: {e}")
            raise

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

