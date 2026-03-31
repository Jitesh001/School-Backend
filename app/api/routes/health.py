import os

from fastapi import APIRouter

router = APIRouter(tags=["Health"])

CONTAINER_ID = os.getenv("HOSTNAME", "local-dev")


@router.get("/health")
def health_check():
    return {"status": "healthy", "container_id": CONTAINER_ID}
