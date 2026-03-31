import os

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

CONTAINER_ID = os.getenv("HOSTNAME", "local-dev")


class ContainerIdMiddleware(BaseHTTPMiddleware):
    """Adds X-Served-By header to every response for load balancer testing."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Served-By"] = CONTAINER_ID
        return response
