from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router as api_router
from app.core.logging import setup_logging
from app.core.settings import get_settings
from app.middleware.request_context import RequestContextMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware


def create_app() -> FastAPI:
  settings = get_settings()

  setup_logging()

  app = FastAPI(title="EchoMind API", version="0.1.0")

  app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
  )

  app.add_middleware(
    RequestContextMiddleware,
    request_id_header=settings.request_id_header,
    op_id_header=settings.op_id_header,
  )

  app.add_middleware(SecurityHeadersMiddleware)

  # Register API routes (includes health and auth)
  app.include_router(api_router)
  return app


app = create_app()

