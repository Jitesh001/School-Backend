import uuid

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import settings


def get_s3_client():
    """Get S3 client using explicit creds if set, otherwise the default AWS credential chain."""
    kwargs = {
        "region_name": settings.AWS_REGION,
        "config": Config(signature_version="s3v4"),
    }
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
        kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY

    return boto3.client("s3", **kwargs)


def generate_presigned_upload_url(file_name: str, content_type: str, folder: str = "uploads") -> dict | None:
    """Generate a pre-signed URL for uploading a file to S3."""
    client = get_s3_client()
    if not client:
        return None

    file_ext = file_name.rsplit(".", 1)[-1] if "." in file_name else ""
    s3_key = f"{folder}/{uuid.uuid4().hex}.{file_ext}" if file_ext else f"{folder}/{uuid.uuid4().hex}"

    try:
        url = client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.AWS_S3_BUCKET,
                "Key": s3_key,
                "ContentType": content_type,
            },
            ExpiresIn=3600,
        )
        return {"upload_url": url, "s3_key": s3_key}
    except ClientError:
        return None


def generate_presigned_download_url(s3_key: str) -> str | None:
    """Generate a pre-signed URL for downloading a file from S3."""
    client = get_s3_client()
    if not client:
        return None

    try:
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.AWS_S3_BUCKET, "Key": s3_key},
            ExpiresIn=3600,
        )
    except ClientError:
        return None
