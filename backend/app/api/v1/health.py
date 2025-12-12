from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
async def health(request: Request) -> dict:
  request_id = getattr(request.state, "request_id", None)
  op_id = getattr(request.state, "op_id", None)
  return {"status": "ok", "request_id": request_id, "op_id": op_id}

