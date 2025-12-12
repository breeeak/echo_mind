import json
import logging
from datetime import datetime


class JsonFormatter(logging.Formatter):
  def format(self, record: logging.LogRecord) -> str:
    payload = {
      "timestamp": datetime.utcnow().isoformat() + "Z",
      "level": record.levelname.lower(),
      "logger": record.name,
      "message": record.getMessage(),
    }
    for key in ("request_id", "op_id", "path", "method", "status_code", "duration_ms", "error_code"):
      if hasattr(record, key):
        payload[key] = getattr(record, key)
    return json.dumps(payload, ensure_ascii=False)


def setup_logging() -> None:
  handler = logging.StreamHandler()
  handler.setFormatter(JsonFormatter())
  logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)


# Create a logger instance for application use
logger = logging.getLogger("echomind")