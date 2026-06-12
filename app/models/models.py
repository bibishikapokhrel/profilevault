import uuid 
from datetime import datetime, timezone
from sqlalchemy import Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.models.base import Base

class Users(Base):
    __tablename__="users"
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    email:Mapped[str]=mapped_column(Text, nullable=False)
    password:Mapped[str]=mapped_column(Text, nullable=False)
    display_name:Mapped[str]=mapped_column(Text, nullable=False)
    picture_key:Mapped[str]=mapped_column(Text, nullable=True)
    created_at:Mapped[datetime]=mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    document:Mapped[list["Document"]]=relationship(back_populates="user",cascade="all,delete-orphan")

class Document(Base):
    __tablename__="documents"
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    user_id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),ForeignKey("users.id"),nullable=False)
    filename:Mapped[str]=mapped_column(Text,nullable=False)
    s3_key:Mapped[str]=mapped_column(Text,nullable=False)
    user:Mapped["Users"]=relationship(back_populates="document")