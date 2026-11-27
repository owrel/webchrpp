from fastapi import APIRouter

health_router = APIRouter(prefix="/api/health")


@health_router.get("")
def get_health() -> bool:
    return True
