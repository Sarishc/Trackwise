from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.db.session import Base
from app.models.enums import CaseType, CaseStatus, Priority


class Case(Base):
    __tablename__ = "cases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(Text, nullable=False)
    type = Column(SQLEnum(CaseType, name="case_type"), nullable=False, index=True)
    status = Column(SQLEnum(CaseStatus, name="case_status"), nullable=False, index=True, default=CaseStatus.OPEN)
    priority = Column(SQLEnum(Priority, name="priority"), nullable=False, default=Priority.MEDIUM)
    merchant_name = Column(Text, nullable=True)
    external_refs = Column(JSONB, nullable=True, default={})
    metadata = Column(JSONB, nullable=True, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User", backref="cases")
    states = relationship("CaseState", back_populates="case", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="case", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="case", cascade="all, delete-orphan")

