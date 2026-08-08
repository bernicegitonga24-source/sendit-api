from datetime import datetime
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    filename: str
    original_filename: str
    file_size: int
    file_type: str

    status: str = Field(default="uploaded")

    # Location data
    city: str = Field(index=True)
    country: str = Field(default="Kenya")

    # Weather data from external API
    weather_data: Optional[str] = Field(default=None)
    weather_fetched_at: Optional[datetime] = None

    # Metadata
    description: Optional[str] = None

    uploader_id: int = Field(foreign_key="user.id")
    uploader: "User" = Relationship(back_populates="documents")

    uploaded_at: datetime = Field(
        default_factory=datetime.utcnow
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )

    # File path on server
    file_path: str


class DocumentCreate(SQLModel):
    city: str = Field(
        min_length=2,
        max_length=100
    )

    country: str = Field(
        default="Kenya",
        min_length=2,
        max_length=100
    )

    description: Optional[str] = None


class DocumentUpdate(SQLModel):
    city: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    country: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    description: Optional[str] = None
