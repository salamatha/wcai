"""
Pydantic schemas for API request/response validation.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, EmailStr


# Auth Schemas
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


# Channel Schemas
class ChannelCreate(BaseModel):
    name: str
    type: str  # whatsapp, facebook, instagram, web
    config: Dict[str, Any]
    is_active: bool = True


class ChannelUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class ChannelResponse(BaseModel):
    id: int
    name: str
    type: str
    config: Dict[str, Any]
    is_active: bool
    created_at: str
    
    class Config:
        from_attributes = True


# Flow Schemas
class FlowCreate(BaseModel):
    name: str
    langflow_flow_id: str
    langflow_base_url: str = "http://localhost:7860"
    description: Optional[str] = None
    is_active: bool = True


class FlowUpdate(BaseModel):
    name: Optional[str] = None
    langflow_flow_id: Optional[str] = None
    langflow_base_url: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class FlowResponse(BaseModel):
    id: int
    name: str
    langflow_flow_id: str
    langflow_base_url: str
    description: Optional[str]
    is_active: bool
    created_at: str
    
    class Config:
        from_attributes = True


# ChannelFlowMapping Schemas
class ChannelFlowMappingCreate(BaseModel):
    channel_id: int
    flow_id: int
    trigger_type: str = "default"  # default, keyword, template
    trigger_value: Optional[str] = None
    is_active: bool = True
    priority: int = 0


class ChannelFlowMappingUpdate(BaseModel):
    channel_id: Optional[int] = None
    flow_id: Optional[int] = None
    trigger_type: Optional[str] = None
    trigger_value: Optional[str] = None
    is_active: Optional[bool] = None
    priority: Optional[int] = None


class ChannelFlowMappingResponse(BaseModel):
    id: int
    channel_id: int
    flow_id: int
    trigger_type: str
    trigger_value: Optional[str]
    is_active: bool
    priority: int
    created_at: str
    channel: Optional[ChannelResponse] = None
    flow: Optional[FlowResponse] = None
    
    class Config:
        from_attributes = True


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "admin"


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    created_at: str
    
    class Config:
        from_attributes = True

