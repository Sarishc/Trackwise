from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum, Text, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.db.session import Base
from enum import Enum


class ArtifactKind(str, Enum):
    EMAIL = "EMAIL"
    CAL_EVENT = "CAL_EVENT"
    DOC = "DOC"
    TRANSACTION = "TRANSACTION"


class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    provider = Column(String(50), nullable=False)  # "gmail", "calendar", etc.
    kind = Column(SQLEnum(ArtifactKind, name="artifact_kind"), nullable=False, index=True)
    external_id = Column(Text, nullable=False)  # Gmail message ID, Calendar event ID, etc.
    title = Column(Text, nullable=False)
    content_text = Column(Text, nullable=True)  # Extracted plain text
    content_json = Column(JSONB, nullable=True, default={})  # Full structured data
    occurred_at = Column(DateTime(timezone=True), nullable=False, index=True)  # Email sent time, event time, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", backref="artifacts")
    links = relationship("ArtifactLink", back_populates="artifact", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_artifact_user_provider', 'user_id', 'provider'),
        Index('idx_artifact_external_id', 'provider', 'external_id'),
    )

