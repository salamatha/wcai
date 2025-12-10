"""
Database models for User, Channel, Flow, and ChannelFlowMapping.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    """User model for authentication."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="admin")  # admin, user, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)


class Channel(Base):
    """Channel model for storing social media channel configurations."""
    
    __tablename__ = "channels"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    type = Column(String, nullable=False)  # whatsapp, facebook, instagram, web
    config = Column(JSON, nullable=False)  # Stores tokens, phone_number_id, etc.
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    mappings = relationship("ChannelFlowMapping", back_populates="channel", cascade="all, delete-orphan")


class Flow(Base):
    """Flow model for storing Langflow flow configurations."""
    
    __tablename__ = "flows"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    langflow_flow_id = Column(String, nullable=False)
    langflow_base_url = Column(String, nullable=False, default="http://localhost:7860")
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    mappings = relationship("ChannelFlowMapping", back_populates="flow", cascade="all, delete-orphan")


class ChannelFlowMapping(Base):
    """Mapping between channels and flows with trigger conditions."""
    
    __tablename__ = "channel_flow_mappings"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("channels.id"), nullable=False)
    flow_id = Column(Integer, ForeignKey("flows.id"), nullable=False)
    trigger_type = Column(String, nullable=False, default="default")  # default, keyword, template
    trigger_value = Column(String, nullable=True)  # For keyword/template triggers
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)  # Higher priority = checked first
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    channel = relationship("Channel", back_populates="mappings")
    flow = relationship("Flow", back_populates="mappings")

