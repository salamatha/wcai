"""
Langflow API Client

Handles HTTP calls to Langflow's API to run flows.
"""

import logging
from typing import Any, Dict, Union

import httpx

logger = logging.getLogger(__name__)


class LangflowClient:
    """Client for interacting with Langflow API."""

    def __init__(self, base_url: str, api_key: str, flow_id: str):
        """
        Initialize Langflow client.
        
        Args:
            base_url: Base URL of Langflow instance (e.g., http://localhost:7860)
            api_key: Langflow API key for authentication
            flow_id: ID or name of the flow to run
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.flow_id = flow_id
        self.client = httpx.AsyncClient(timeout=30.0)

    async def run_flow(self, user_message: str, session_id: str = None) -> Dict[str, Any]:
        """
        Run a Langflow flow with the given user message.
        
        Args:
            user_message: The user's message text
            session_id: Optional session ID for conversation continuity
            
        Returns:
            The response from Langflow API
            
        Raises:
            httpx.HTTPError: If the API call fails
        """
        # Use stream=false as query parameter (matching Langflow's curl format)
        url = f"{self.base_url}/api/v1/run/{self.flow_id}?stream=false"
        
        # Prepare request payload matching Langflow's exact format
        payload = {
            "output_type": "chat",
            "input_type": "chat",
            "input_value": user_message,
        }
        
        # Add session_id if provided
        if session_id:
            payload["session_id"] = session_id
        else:
            # Langflow example shows session_id, but it's optional
            # We'll omit it if not provided
            pass

        headers = {
            "Content-Type": "application/json",
        }
        
        # Note: Langflow's curl example doesn't show API key header
        # Only add if explicitly provided (some setups may need it)
        if self.api_key:
            headers["x-api-key"] = self.api_key
            logger.debug("Using API key for authentication")
        else:
            logger.info("No API key - using format from Langflow UI (no auth header)")

        logger.info(f"Calling Langflow API: {url}")
        logger.debug(f"Payload: {payload}")

        try:
            response = await self.client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            
            # Log raw response for debugging
            response_text = response.text
            logger.debug(f"Langflow raw response (first 500 chars): {response_text[:500]}")
            logger.debug(f"Langflow response status: {response.status_code}")
            logger.debug(f"Langflow response headers: {dict(response.headers)}")
            
            # Check if response is empty
            if not response_text or not response_text.strip():
                logger.error("Langflow returned empty response")
                raise ValueError("Langflow API returned empty response")
            
            # Check if response is HTML (frontend page) - indicates authentication/redirect issue
            if response_text.strip().lower().startswith("<!doctype html>") or "<html" in response_text.lower():
                logger.error("Langflow returned HTML instead of JSON - likely authentication issue")
                logger.error("This usually means:")
                logger.error("  1. API key is invalid or not being accepted")
                logger.error("  2. Langflow requires different authentication")
                logger.error("  3. The endpoint is redirecting to frontend")
                logger.error(f"Response Content-Type: {response.headers.get('content-type', 'unknown')}")
                logger.error(f"Response status: {response.status_code}")
                raise ValueError(
                    "Langflow returned HTML instead of JSON. "
                    "Check API key authentication. Response appears to be the frontend page."
                )
            
            # Try to parse JSON
            try:
                result = response.json()
                logger.info(f"Langflow API response parsed successfully. Type: {type(result)}")
                logger.info(f"Full Langflow response structure: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
                logger.debug(f"Full Langflow response: {result}")
                return result
            except ValueError as json_error:
                logger.error(f"Failed to parse Langflow response as JSON: {json_error}")
                logger.error(f"Response content (first 500 chars): {response_text[:500]}")
                # If it's plain text (but not HTML), wrap it in a response structure
                if response_text.strip() and not response_text.strip().lower().startswith("<!doctype"):
                    logger.warning("Langflow returned plain text instead of JSON, wrapping it")
                    return {
                        "outputs": [{
                            "outputs": {
                                "response_text": response_text.strip()
                            }
                        }]
                    }
                raise ValueError(f"Langflow API returned invalid JSON: {json_error}") from json_error

        except httpx.HTTPStatusError as e:
            logger.error(f"Langflow API returned error status: {e.response.status_code}")
            logger.error(f"Response text: {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Request to Langflow API failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error calling Langflow API: {e}", exc_info=True)
            raise

    def extract_response(self, langflow_response: Dict[str, Any]) -> Union[str, Dict[str, Any]]:
        """
        Extract the response from Langflow's API response.
        
        Langflow returns a response with the following structure:
        {
            "session_id": "...",
            "outputs": [
                {
                    "outputs": {
                        "response_text": "..."  # or other output keys
                    }
                }
            ]
        }
        
        If Langflow returns a structured message (e.g., template), it will be returned as a dict.
        Otherwise, returns the text string.
        
        Args:
            langflow_response: The response dictionary from Langflow API
            
        Returns:
            Either a string (plain text response) or a dict (structured message like template)
        """
        logger.info("=" * 60)
        logger.info("EXTRACTING RESPONSE FROM LANGFLOW")
        logger.info("=" * 60)
        logger.info(f"Response type: {type(langflow_response)}")
        logger.info(f"Response keys: {list(langflow_response.keys()) if isinstance(langflow_response, dict) else 'Not a dict'}")
        logger.info(f"Full response: {langflow_response}")
        logger.info("=" * 60)
        
        try:
            # Check if response is a structured message (e.g., template)
            # Look for type: "template" in the response
            if isinstance(langflow_response, dict):
                if langflow_response.get("type") == "template":
                    # Return the structured message as-is
                    return langflow_response
            
            # Try to extract from outputs
            if "outputs" in langflow_response and langflow_response["outputs"]:
                # Get the first output
                first_output = langflow_response["outputs"][0]
                logger.info(f"First output type: {type(first_output)}, keys: {list(first_output.keys()) if isinstance(first_output, dict) else 'Not a dict'}")
                
                # Check if it's a dict with outputs key
                if isinstance(first_output, dict):
                    # Handle case where outputs is a list (new Langflow structure)
                    if "outputs" in first_output:
                        outputs = first_output["outputs"]
                        logger.info(f"Outputs type: {type(outputs)}")
                        
                        # If outputs is a list, get the first item
                        if isinstance(outputs, list) and len(outputs) > 0:
                            logger.info("Outputs is a list, getting first item")
                            output_item = outputs[0]
                            logger.info(f"Output item type: {type(output_item)}, keys: {list(output_item.keys()) if isinstance(output_item, dict) else 'Not a dict'}")
                            
                            # Try to extract from results.message.text
                            if isinstance(output_item, dict):
                                # Path 1: results.message.text
                                if "results" in output_item:
                                    results = output_item["results"]
                                    if isinstance(results, dict) and "message" in results:
                                        message = results["message"]
                                        if isinstance(message, dict):
                                            # Try message.text first
                                            if "text" in message:
                                                text = message["text"]
                                                if isinstance(text, str) and text:
                                                    logger.info(f"Found text in results.message.text: {text}")
                                                    return text
                                            # Try message.data.text
                                            if "data" in message and isinstance(message["data"], dict):
                                                if "text" in message["data"]:
                                                    text = message["data"]["text"]
                                                    if isinstance(text, str) and text:
                                                        logger.info(f"Found text in results.message.data.text: {text}")
                                                        return text
                                
                                # Path 2: outputs.message.message
                                if "outputs" in output_item:
                                    output_outputs = output_item["outputs"]
                                    if isinstance(output_outputs, dict) and "message" in output_outputs:
                                        msg_obj = output_outputs["message"]
                                        if isinstance(msg_obj, dict) and "message" in msg_obj:
                                            text = msg_obj["message"]
                                            if isinstance(text, str) and text:
                                                logger.info(f"Found text in outputs.message.message: {text}")
                                                return text
                                
                                # Path 3: messages[0].message
                                if "messages" in output_item and isinstance(output_item["messages"], list):
                                    if len(output_item["messages"]) > 0:
                                        first_msg = output_item["messages"][0]
                                        if isinstance(first_msg, dict) and "message" in first_msg:
                                            text = first_msg["message"]
                                            if isinstance(text, str) and text:
                                                logger.info(f"Found text in messages[0].message: {text}")
                                                return text
                                
                                # Path 4: artifacts.message
                                if "artifacts" in output_item:
                                    artifacts = output_item["artifacts"]
                                    if isinstance(artifacts, dict) and "message" in artifacts:
                                        text = artifacts["message"]
                                        if isinstance(text, str) and text:
                                            logger.info(f"Found text in artifacts.message: {text}")
                                            return text
                        
                        # If outputs is a dict (old structure)
                        elif isinstance(outputs, dict):
                            logger.info(f"Outputs is a dict, keys: {list(outputs.keys())}")
                            
                            # Check if output is a structured message (template)
                            if outputs.get("type") == "template":
                                return outputs
                        
                        # Try common output keys (expanded list)
                        for key in ["response_text", "text", "message", "output", "result", "data", "content", "response"]:
                            if key in outputs:
                                value = outputs[key]
                                logger.info(f"Found key '{key}' in outputs: {value} (type: {type(value)})")
                                # Check if value is a structured message
                                if isinstance(value, dict) and value.get("type") == "template":
                                    return value
                                # Handle both string and dict responses
                                if isinstance(value, str):
                                    logger.info(f"Returning string value from key '{key}': {value}")
                                    return value
                                elif isinstance(value, dict):
                                    # Check for text field in dict
                                    if "text" in value:
                                        logger.info(f"Found 'text' in dict value: {value['text']}")
                                        return value["text"]
                                    # Check for message field in dict
                                    if "message" in value:
                                        msg_val = value["message"]
                                        if isinstance(msg_val, str):
                                            logger.info(f"Found 'message' string in dict: {msg_val}")
                                            return msg_val
                                    # Recursively search dict
                                    text = self._extract_text_from_dict(value)
                                    if text:
                                        logger.info(f"Extracted text from dict recursively: {text}")
                                        return text
                                elif isinstance(value, list) and len(value) > 0:
                                    # Sometimes responses are in a list
                                    logger.info(f"Value is a list with {len(value)} items")
                                    first_item = value[0]
                                    if isinstance(first_item, str):
                                        logger.info(f"First list item is string: {first_item}")
                                        return first_item
                                    elif isinstance(first_item, dict):
                                        if first_item.get("type") == "template":
                                            return first_item
                                        elif "text" in first_item:
                                            logger.info(f"Found 'text' in first list item: {first_item['text']}")
                                            return first_item["text"]
                                        # Recursively search
                                        text = self._extract_text_from_dict(first_item)
                                        if text:
                                            logger.info(f"Extracted text from list item recursively: {text}")
                                            return text
                    
                    # If outputs dict has direct text fields
                    for key in ["response_text", "text", "message", "output", "result"]:
                        if key in first_output:
                            value = first_output[key]
                            # Check if value is a structured message
                            if isinstance(value, dict) and value.get("type") == "template":
                                return value
                            if isinstance(value, str):
                                return value
                    
                    # Last resort: try to get any string value (but skip input_value)
                    logger.info("Trying last resort: searching all values in first_output")
                    for key, value in first_output.items():
                        # Skip input-related keys
                        if key in ["input_value", "input", "inputs"]:
                            logger.info(f"Skipping input key: {key}")
                            continue
                        if isinstance(value, dict):
                            # Check for structured messages first
                            if value.get("type") == "template":
                                return value
                            # Recursively search for text
                            text = self._extract_text_from_dict(value)
                            if text:
                                logger.info(f"Found text in key '{key}': {text}")
                                return text
                        elif isinstance(value, str) and value:
                            logger.info(f"Found string value in key '{key}': {value}")
                            return value
            
            # If we have a direct message or text field at top level
            for key in ["message", "text", "response", "output"]:
                if key in langflow_response:
                    value = langflow_response[key]
                    if isinstance(value, str):
                        return value
            
            logger.warning(f"Could not extract response text from Langflow response: {langflow_response}")
            return ""
            
        except Exception as e:
            logger.error(f"Error extracting response from Langflow output: {e}", exc_info=True)
            return ""

    def _extract_text_from_dict(self, data: Dict[str, Any]) -> str:
        """Recursively extract text from a nested dictionary."""
        if isinstance(data, str):
            return data
        elif isinstance(data, dict):
            for key in ["text", "message", "content", "value"]:
                if key in data:
                    value = data[key]
                    if isinstance(value, str):
                        return value
            # Recursively search
            for value in data.values():
                result = self._extract_text_from_dict(value)
                if result:
                    return result
        elif isinstance(data, list):
            for item in data:
                result = self._extract_text_from_dict(item)
                if result:
                    return result
        return ""

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

