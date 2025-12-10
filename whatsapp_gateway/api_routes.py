"""
REST API routes for channels, flows, mappings, and authentication.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from database import get_db
from db_models import User, Channel, Flow, ChannelFlowMapping
from api_schemas import (
    LoginRequest, LoginResponse,
    ChannelCreate, ChannelUpdate, ChannelResponse,
    FlowCreate, FlowUpdate, FlowResponse,
    ChannelFlowMappingCreate, ChannelFlowMappingUpdate, ChannelFlowMappingResponse,
    UserCreate, UserResponse
)
from auth import (
    verify_password, get_password_hash, create_access_token,
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
)
from datetime import timedelta

router = APIRouter(prefix="/api", tags=["api"])


# Authentication Routes
@router.post("/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token."""
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user={
            "id": user.id,
            "email": user.email,
            "role": user.role
        }
    )


@router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current authenticated user information."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
        created_at=current_user.created_at.isoformat() if current_user.created_at else None
    )


# Channel Routes
@router.get("/channels", response_model=List[ChannelResponse])
async def list_channels(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all channels."""
    channels = db.query(Channel).offset(skip).limit(limit).all()
    return [
        ChannelResponse(
            id=ch.id,
            name=ch.name,
            type=ch.type,
            config=ch.config,
            is_active=ch.is_active,
            created_at=ch.created_at.isoformat() if ch.created_at else None
        )
        for ch in channels
    ]


@router.post("/channels", response_model=ChannelResponse, status_code=status.HTTP_201_CREATED)
async def create_channel(
    channel_data: ChannelCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new channel."""
    channel = Channel(
        name=channel_data.name,
        type=channel_data.type,
        config=channel_data.config,
        is_active=channel_data.is_active
    )
    db.add(channel)
    db.commit()
    db.refresh(channel)
    
    return ChannelResponse(
        id=channel.id,
        name=channel.name,
        type=channel.type,
        config=channel.config,
        is_active=channel.is_active,
        created_at=channel.created_at.isoformat() if channel.created_at else None
    )


@router.get("/channels/{channel_id}", response_model=ChannelResponse)
async def get_channel(
    channel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific channel by ID."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return ChannelResponse(
        id=channel.id,
        name=channel.name,
        type=channel.type,
        config=channel.config,
        is_active=channel.is_active,
        created_at=channel.created_at.isoformat() if channel.created_at else None
    )


@router.put("/channels/{channel_id}", response_model=ChannelResponse)
async def update_channel(
    channel_id: int,
    channel_data: ChannelUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a channel."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    if channel_data.name is not None:
        channel.name = channel_data.name
    if channel_data.type is not None:
        channel.type = channel_data.type
    if channel_data.config is not None:
        channel.config = channel_data.config
    if channel_data.is_active is not None:
        channel.is_active = channel_data.is_active
    
    db.commit()
    db.refresh(channel)
    
    return ChannelResponse(
        id=channel.id,
        name=channel.name,
        type=channel.type,
        config=channel.config,
        is_active=channel.is_active,
        created_at=channel.created_at.isoformat() if channel.created_at else None
    )


@router.delete("/channels/{channel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_channel(
    channel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a channel."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    db.delete(channel)
    db.commit()
    return None


# Flow Routes
@router.get("/flows", response_model=List[FlowResponse])
async def list_flows(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all flows."""
    flows = db.query(Flow).offset(skip).limit(limit).all()
    return [
        FlowResponse(
            id=f.id,
            name=f.name,
            langflow_flow_id=f.langflow_flow_id,
            langflow_base_url=f.langflow_base_url,
            description=f.description,
            is_active=f.is_active,
            created_at=f.created_at.isoformat() if f.created_at else None
        )
        for f in flows
    ]


@router.post("/flows", response_model=FlowResponse, status_code=status.HTTP_201_CREATED)
async def create_flow(
    flow_data: FlowCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new flow."""
    flow = Flow(
        name=flow_data.name,
        langflow_flow_id=flow_data.langflow_flow_id,
        langflow_base_url=flow_data.langflow_base_url,
        description=flow_data.description,
        is_active=flow_data.is_active
    )
    db.add(flow)
    db.commit()
    db.refresh(flow)
    
    return FlowResponse(
        id=flow.id,
        name=flow.name,
        langflow_flow_id=flow.langflow_flow_id,
        langflow_base_url=flow.langflow_base_url,
        description=flow.description,
        is_active=flow.is_active,
        created_at=flow.created_at.isoformat() if flow.created_at else None
    )


@router.get("/flows/{flow_id}", response_model=FlowResponse)
async def get_flow(
    flow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific flow by ID."""
    flow = db.query(Flow).filter(Flow.id == flow_id).first()
    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")
    return FlowResponse(
        id=flow.id,
        name=flow.name,
        langflow_flow_id=flow.langflow_flow_id,
        langflow_base_url=flow.langflow_base_url,
        description=flow.description,
        is_active=flow.is_active,
        created_at=flow.created_at.isoformat() if flow.created_at else None
    )


@router.put("/flows/{flow_id}", response_model=FlowResponse)
async def update_flow(
    flow_id: int,
    flow_data: FlowUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a flow."""
    flow = db.query(Flow).filter(Flow.id == flow_id).first()
    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")
    
    if flow_data.name is not None:
        flow.name = flow_data.name
    if flow_data.langflow_flow_id is not None:
        flow.langflow_flow_id = flow_data.langflow_flow_id
    if flow_data.langflow_base_url is not None:
        flow.langflow_base_url = flow_data.langflow_base_url
    if flow_data.description is not None:
        flow.description = flow_data.description
    if flow_data.is_active is not None:
        flow.is_active = flow_data.is_active
    
    db.commit()
    db.refresh(flow)
    
    return FlowResponse(
        id=flow.id,
        name=flow.name,
        langflow_flow_id=flow.langflow_flow_id,
        langflow_base_url=flow.langflow_base_url,
        description=flow.description,
        is_active=flow.is_active,
        created_at=flow.created_at.isoformat() if flow.created_at else None
    )


@router.delete("/flows/{flow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_flow(
    flow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a flow."""
    flow = db.query(Flow).filter(Flow.id == flow_id).first()
    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")
    
    db.delete(flow)
    db.commit()
    return None


# ChannelFlowMapping Routes
@router.get("/channel-mappings", response_model=List[ChannelFlowMappingResponse])
async def list_channel_mappings(
    skip: int = 0,
    limit: int = 100,
    channel_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all channel-flow mappings."""
    query = db.query(ChannelFlowMapping)
    if channel_id:
        query = query.filter(ChannelFlowMapping.channel_id == channel_id)
    
    mappings = query.order_by(desc(ChannelFlowMapping.priority)).offset(skip).limit(limit).all()
    
    return [
        ChannelFlowMappingResponse(
            id=m.id,
            channel_id=m.channel_id,
            flow_id=m.flow_id,
            trigger_type=m.trigger_type,
            trigger_value=m.trigger_value,
            is_active=m.is_active,
            priority=m.priority,
            created_at=m.created_at.isoformat() if m.created_at else None,
            channel=ChannelResponse(
                id=m.channel.id,
                name=m.channel.name,
                type=m.channel.type,
                config=m.channel.config,
                is_active=m.channel.is_active,
                created_at=m.channel.created_at.isoformat() if m.channel.created_at else None
            ) if m.channel else None,
            flow=FlowResponse(
                id=m.flow.id,
                name=m.flow.name,
                langflow_flow_id=m.flow.langflow_flow_id,
                langflow_base_url=m.flow.langflow_base_url,
                description=m.flow.description,
                is_active=m.flow.is_active,
                created_at=m.flow.created_at.isoformat() if m.flow.created_at else None
            ) if m.flow else None
        )
        for m in mappings
    ]


@router.post("/channel-mappings", response_model=ChannelFlowMappingResponse, status_code=status.HTTP_201_CREATED)
async def create_channel_mapping(
    mapping_data: ChannelFlowMappingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new channel-flow mapping."""
    # Verify channel and flow exist
    channel = db.query(Channel).filter(Channel.id == mapping_data.channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    
    flow = db.query(Flow).filter(Flow.id == mapping_data.flow_id).first()
    if not flow:
        raise HTTPException(status_code=404, detail="Flow not found")
    
    mapping = ChannelFlowMapping(
        channel_id=mapping_data.channel_id,
        flow_id=mapping_data.flow_id,
        trigger_type=mapping_data.trigger_type,
        trigger_value=mapping_data.trigger_value,
        is_active=mapping_data.is_active,
        priority=mapping_data.priority
    )
    db.add(mapping)
    db.commit()
    db.refresh(mapping)
    
    return ChannelFlowMappingResponse(
        id=mapping.id,
        channel_id=mapping.channel_id,
        flow_id=mapping.flow_id,
        trigger_type=mapping.trigger_type,
        trigger_value=mapping.trigger_value,
        is_active=mapping.is_active,
        priority=mapping.priority,
        created_at=mapping.created_at.isoformat() if mapping.created_at else None
    )


@router.get("/channel-mappings/{mapping_id}", response_model=ChannelFlowMappingResponse)
async def get_channel_mapping(
    mapping_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific channel-flow mapping by ID."""
    mapping = db.query(ChannelFlowMapping).filter(ChannelFlowMapping.id == mapping_id).first()
    if not mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")
    
    return ChannelFlowMappingResponse(
        id=mapping.id,
        channel_id=mapping.channel_id,
        flow_id=mapping.flow_id,
        trigger_type=mapping.trigger_type,
        trigger_value=mapping.trigger_value,
        is_active=mapping.is_active,
        priority=mapping.priority,
        created_at=mapping.created_at.isoformat() if mapping.created_at else None,
        channel=ChannelResponse(
            id=mapping.channel.id,
            name=mapping.channel.name,
            type=mapping.channel.type,
            config=mapping.channel.config,
            is_active=mapping.channel.is_active,
            created_at=mapping.channel.created_at.isoformat() if mapping.channel.created_at else None
        ) if mapping.channel else None,
        flow=FlowResponse(
            id=mapping.flow.id,
            name=mapping.flow.name,
            langflow_flow_id=mapping.flow.langflow_flow_id,
            langflow_base_url=mapping.flow.langflow_base_url,
            description=mapping.flow.description,
            is_active=mapping.flow.is_active,
            created_at=mapping.flow.created_at.isoformat() if mapping.flow.created_at else None
        ) if mapping.flow else None
    )


@router.put("/channel-mappings/{mapping_id}", response_model=ChannelFlowMappingResponse)
async def update_channel_mapping(
    mapping_id: int,
    mapping_data: ChannelFlowMappingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a channel-flow mapping."""
    mapping = db.query(ChannelFlowMapping).filter(ChannelFlowMapping.id == mapping_id).first()
    if not mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")
    
    if mapping_data.channel_id is not None:
        channel = db.query(Channel).filter(Channel.id == mapping_data.channel_id).first()
        if not channel:
            raise HTTPException(status_code=404, detail="Channel not found")
        mapping.channel_id = mapping_data.channel_id
    
    if mapping_data.flow_id is not None:
        flow = db.query(Flow).filter(Flow.id == mapping_data.flow_id).first()
        if not flow:
            raise HTTPException(status_code=404, detail="Flow not found")
        mapping.flow_id = mapping_data.flow_id
    
    if mapping_data.trigger_type is not None:
        mapping.trigger_type = mapping_data.trigger_type
    if mapping_data.trigger_value is not None:
        mapping.trigger_value = mapping_data.trigger_value
    if mapping_data.is_active is not None:
        mapping.is_active = mapping_data.is_active
    if mapping_data.priority is not None:
        mapping.priority = mapping_data.priority
    
    db.commit()
    db.refresh(mapping)
    
    return ChannelFlowMappingResponse(
        id=mapping.id,
        channel_id=mapping.channel_id,
        flow_id=mapping.flow_id,
        trigger_type=mapping.trigger_type,
        trigger_value=mapping.trigger_value,
        is_active=mapping.is_active,
        priority=mapping.priority,
        created_at=mapping.created_at.isoformat() if mapping.created_at else None
    )


@router.delete("/channel-mappings/{mapping_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_channel_mapping(
    mapping_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a channel-flow mapping."""
    mapping = db.query(ChannelFlowMapping).filter(ChannelFlowMapping.id == mapping_id).first()
    if not mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")
    
    db.delete(mapping)
    db.commit()
    return None

