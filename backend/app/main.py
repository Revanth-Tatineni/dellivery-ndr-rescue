import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers.health_controller import router as health_router
from app.core.config import settings
from app.core.database import Database
from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import setup_logging
from app.core.request_context import RequestContextMiddleware

setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.database = Database(
        settings.MONGODB_URI.get_secret_value(), settings.MONGODB_DATABASE
    )
    logger.info("application started", extra={"environment": settings.ENVIRONMENT})
    yield
    await app.state.database.close()
    logger.info("application stopped")


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestContextMiddleware)

register_exception_handlers(app)
app.include_router(health_router)
