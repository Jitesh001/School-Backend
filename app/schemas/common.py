from pydantic import BaseModel


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_type: str
    user_id: str


class PresignedUrlRequest(BaseModel):
    file_name: str
    content_type: str
    folder: str = "uploads"


class PresignedUrlResponse(BaseModel):
    upload_url: str
    s3_key: str


class MessageResponse(BaseModel):
    message: str
