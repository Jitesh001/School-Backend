import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import dashboard, health, student, teacher, upload
from app.core.config import settings
from app.middleware.container_id import ContainerIdMiddleware

# Structured logging
logging.basicConfig(
    level=logging.INFO,
    format='{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}',
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("nvm-school")

app = FastAPI(
    title="Nutan Vidya Mandir School API",
    description="Backend API for NVM School Management System",
    version="1.0.0",
    root_path="/api",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Container ID middleware (for load balancer testing)
app.add_middleware(ContainerIdMiddleware)

# Routes
app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(student.router)
app.include_router(teacher.router)
app.include_router(upload.router)


@app.get("/")
def root():
    return {"message": "Nutan Vidya Mandir School API", "version": "1.0.0"}


# Dev-only stress endpoint for Auto Scaling testing
if settings.APP_ENV == "development":

    @app.get("/dev/stress")
    async def stress():
        """Burns CPU for ~2 seconds — use to trigger CloudWatch alarms and Auto Scaling."""
        result = sum(i * i for i in range(10_000_000))
        return {"result": result}
