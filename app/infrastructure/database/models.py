from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, Float, Text, ForeignKey, JSON, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
from app.infrastructure.database.database import Base, engine
from app.core.config import settings
from app.domain.entities.user import UserRole
from app.domain.entities.item import ItemType, ItemStatus
from app.domain.entities.claim import ClaimStatus

# Determine column type based on database
EmbeddingColumn = JSON if settings.database_url.startswith("sqlite") else ARRAY(Float)


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.USER, nullable=False)
    photo_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    items = relationship("ItemModel", back_populates="user")
    claims_as_claimant = relationship("ClaimModel", foreign_keys="ClaimModel.claimant_id", back_populates="claimant")
    notifications = relationship("NotificationModel", back_populates="user")


class ItemModel(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    item_type = Column(SQLEnum(ItemType), nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String, nullable=False)
    date = Column(DateTime, nullable=False)
    image_path = Column(String, nullable=False)
    embedding = Column(EmbeddingColumn, nullable=False)
    status = Column(SQLEnum(ItemStatus), default=ItemStatus.ACTIVE, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("UserModel", back_populates="items")
    claims = relationship("ClaimModel", back_populates="item")


class ClaimModel(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    claimant_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(ClaimStatus), default=ClaimStatus.PENDING, nullable=False)
    message = Column(Text, nullable=True)
    bill_image_path = Column(String, nullable=True)
    proof_image_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)

    item = relationship("ItemModel", back_populates="claims")
    claimant = relationship("UserModel", foreign_keys=[claimant_id], back_populates="claims_as_claimant")


class NotificationModel(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    item_id = Column(Integer, nullable=True)
    claim_id = Column(Integer, nullable=True)
    contact_name = Column(String, nullable=True)
    contact_email = Column(String, nullable=True)
    is_read = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("UserModel", back_populates="notifications")
