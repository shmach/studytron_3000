from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/health", tags=["health"])


class Health(BaseModel):
    status: Literal["ok"]


@router.get("", operation_id="get_health")
def get_health() -> Health:
    """Answers as soon as the server accepts requests.

    The desktop app polls this after starting the server, to know when it is safe to open the
    window. It does no work on purpose: if it answers, the server is up.
    """
    return Health(status="ok")
