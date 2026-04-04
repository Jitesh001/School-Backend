import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.s3 import generate_presigned_download_url, generate_presigned_upload_url
from app.schemas.common import PresignedUrlRequest, PresignedUrlResponse

router = APIRouter(prefix="/upload", tags=["Upload"])

LOCAL_UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent.parent / "uploads"
LOCAL_UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/presigned-url", response_model=PresignedUrlResponse)
def get_presigned_url(data: PresignedUrlRequest):
    """Get a pre-signed URL for S3 upload. Only works when AWS is configured."""
    result = generate_presigned_upload_url(data.file_name, data.content_type, data.folder)
    if not result:
        raise HTTPException(status_code=503, detail="S3 not configured. Use /upload/local for dev.")
    return PresignedUrlResponse(**result)


@router.post("/local")
def upload_local(file: UploadFile = File(...), folder: str = Form(default="uploads")):
    """Local file upload for development (replaces S3 in dev mode)."""
    file_ext = file.filename.rsplit(".", 1)[-1] if file.filename and "." in file.filename else ""
    unique_name = f"{uuid.uuid4().hex}.{file_ext}" if file_ext else uuid.uuid4().hex
    folder_path = LOCAL_UPLOAD_DIR / folder
    folder_path.mkdir(parents=True, exist_ok=True)
    file_path = folder_path / unique_name

    with open(file_path, "wb") as f:
        content = file.file.read()
        if len(content) > 5 * 1024 * 1024:  # 5MB limit
            raise HTTPException(status_code=413, detail="File too large. Max 5MB.")
        f.write(content)

    s3_key = f"{folder}/{unique_name}"
    return {"file_name": file.filename, "s3_key": s3_key, "url": f"/api/upload/files/{s3_key}"}


@router.get("/files/{folder}/{filename}")
def serve_local_file(folder: str, filename: str):
    """Serve locally uploaded files in dev mode."""
    file_path = LOCAL_UPLOAD_DIR / folder / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)


@router.get("/download-url")
def get_download_url(s3_key: str):
    """Get download URL — presigned S3 URL in prod, local path in dev."""
    url = generate_presigned_download_url(s3_key)
    if url:
        return {"url": url}
    return {"url": f"/api/upload/files/{s3_key}"}
