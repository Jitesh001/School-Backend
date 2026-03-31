from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class StudentSignup(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    middle_name: str = Field(default="", max_length=100)
    surname: str = Field(..., min_length=1, max_length=100)
    address_line1: str = Field(..., min_length=1, max_length=255)
    address_line2: str = Field(default="", max_length=255)
    dob: date
    standard: int = Field(..., ge=1, le=10)
    parent_mobile: str = Field(..., min_length=10, max_length=15)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6)
    profile_photo_url: str | None = None


class StudentLogin(BaseModel):
    email: str
    password: str


class StudentUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=100)
    middle_name: str | None = Field(None, max_length=100)
    surname: str | None = Field(None, min_length=1, max_length=100)
    address_line1: str | None = Field(None, min_length=1, max_length=255)
    address_line2: str | None = Field(None, max_length=255)
    dob: date | None = None
    standard: int | None = Field(None, ge=1, le=10)
    parent_mobile: str | None = Field(None, min_length=10, max_length=15)
    profile_photo_url: str | None = None


class StudentDocumentOut(BaseModel):
    id: UUID
    file_name: str
    s3_key: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class StudentOut(BaseModel):
    id: UUID
    first_name: str
    middle_name: str
    surname: str
    address_line1: str
    address_line2: str
    dob: date
    standard: int
    parent_mobile: str
    email: str
    profile_photo_url: str | None
    created_at: datetime
    updated_at: datetime
    documents: list[StudentDocumentOut] = []

    model_config = {"from_attributes": True}


class StudentListOut(BaseModel):
    id: UUID
    first_name: str
    surname: str
    standard: int
    email: str
    profile_photo_url: str | None

    model_config = {"from_attributes": True}
