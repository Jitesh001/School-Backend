from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class TeacherSignup(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    middle_name: str = Field(default="", max_length=100)
    surname: str = Field(..., min_length=1, max_length=100)
    address_line1: str = Field(..., min_length=1, max_length=255)
    address_line2: str = Field(default="", max_length=255)
    dob: date
    qualification: str = Field(..., min_length=1, max_length=255)
    mobile: str = Field(..., min_length=10, max_length=15)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6)
    profile_photo_url: str | None = None


class TeacherLogin(BaseModel):
    email: str
    password: str


class TeacherUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=100)
    middle_name: str | None = Field(None, max_length=100)
    surname: str | None = Field(None, min_length=1, max_length=100)
    address_line1: str | None = Field(None, min_length=1, max_length=255)
    address_line2: str | None = Field(None, max_length=255)
    dob: date | None = None
    qualification: str | None = Field(None, min_length=1, max_length=255)
    mobile: str | None = Field(None, min_length=10, max_length=15)
    profile_photo_url: str | None = None


class SubjectOut(BaseModel):
    id: UUID
    subject_name: str

    model_config = {"from_attributes": True}


class SubjectCreate(BaseModel):
    subject_name: str = Field(..., min_length=1, max_length=100)


class TeacherDocumentOut(BaseModel):
    id: UUID
    file_name: str
    s3_key: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class TeacherOut(BaseModel):
    id: UUID
    first_name: str
    middle_name: str
    surname: str
    address_line1: str
    address_line2: str
    dob: date
    qualification: str
    mobile: str
    email: str
    profile_photo_url: str | None
    created_at: datetime
    updated_at: datetime
    subjects: list[SubjectOut] = []
    documents: list[TeacherDocumentOut] = []

    model_config = {"from_attributes": True}


class TeacherListOut(BaseModel):
    id: UUID
    first_name: str
    surname: str
    qualification: str
    email: str
    profile_photo_url: str | None

    model_config = {"from_attributes": True}
