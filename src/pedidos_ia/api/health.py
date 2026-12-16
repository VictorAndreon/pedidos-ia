from typing import Annotated

from fastapi import APIRouter, Depends

from pedidos_ia.core.config import Settings, get_settings

router = APIRouter(
    prefix="/health",
    tags=["health"]
)

@router.get("")
async def health(
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str]:
    return {"status": "ok", "ambiente": settings.app_env}
