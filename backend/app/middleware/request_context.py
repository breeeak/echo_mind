import logging
import time
from uuid import uuid4
from contextvars import ContextVar

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


# Context variable for request-scoped data (similar to Flask's g)
_request_id_var: ContextVar[str] = ContextVar('request_id', default=None)
_op_id_var: ContextVar[str] = ContextVar('op_id', default=None)


class RequestContext:
    """Request context holder (similar to Flask's g object)."""
    
    @property
    def request_id(self) -> str:
        return _request_id_var.get()
    
    @property
    def op_id(self) -> str:
        return _op_id_var.get()


# Global context object
g = RequestContext()


class RequestContextMiddleware(BaseHTTPMiddleware):
  """
  Placeholder middleware for requestId/opId propagation.
  """

  def __init__(self, app, request_id_header: str, op_id_header: str):
    super().__init__(app)
    self.request_id_header = request_id_header
    self.op_id_header = op_id_header

  async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
    start = time.perf_counter()
    request_id = request.headers.get(self.request_id_header) or f"req-{uuid4()}"
    op_id = request.headers.get(self.op_id_header)

    # Set context variables
    _request_id_var.set(request_id)
    _op_id_var.set(op_id)
    
    # Also set on request.state for backward compatibility
    request.state.request_id = request_id
    request.state.op_id = op_id

    response = await call_next(request)
    response.headers[self.request_id_header] = request_id
    if op_id:
      response.headers[self.op_id_header] = op_id

    duration_ms = (time.perf_counter() - start) * 1000
    logger = logging.getLogger("app.request")
    logger.info(
      "request.completed",
      extra={
        "request_id": request_id,
        "op_id": op_id,
        "path": request.url.path,
        "method": request.method,
        "status_code": response.status_code,
        "duration_ms": round(duration_ms, 2),
      },
    )
    return response

