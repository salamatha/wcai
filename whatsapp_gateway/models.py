"""
Data models for WhatsApp webhook payloads and messages.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class WhatsAppText(BaseModel):
    """WhatsApp text message content."""

    body: str


class WhatsAppMessage(BaseModel):
    """WhatsApp message object."""

    from_: str = Field(..., alias="from")
    id: str
    timestamp: str
    type: str
    text: Optional[WhatsAppText] = None
    # Add other message types as needed (image, video, etc.)

    class Config:
        populate_by_name = True


class WhatsAppMetadata(BaseModel):
    """WhatsApp webhook metadata."""

    display_phone_number: str
    phone_number_id: str


class WhatsAppValue(BaseModel):
    """WhatsApp webhook value object."""

    messaging_product: str
    metadata: WhatsAppMetadata
    contacts: Optional[List[Dict[str, Any]]] = None
    messages: Optional[List[WhatsAppMessage]] = None
    statuses: Optional[List[Dict[str, Any]]] = None


class WhatsAppChange(BaseModel):
    """WhatsApp webhook change object."""

    value: WhatsAppValue
    field: str


class WhatsAppEntry(BaseModel):
    """WhatsApp webhook entry object."""

    id: str
    changes: List[WhatsAppChange]


class WhatsAppWebhookPayload(BaseModel):
    """Complete WhatsApp webhook payload."""

    object: str
    entry: List[WhatsAppEntry]

