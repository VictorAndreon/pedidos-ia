from fastapi import APIRouter

from pedidos_ia.core.config import SettingsDep

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health(
    settings: SettingsDep,
) -> dict[str, str]:
    return {"status": "ok", "ambiente": settings.app_env}
