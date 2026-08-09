from app.routers.root import router as root_router
from app.routers.matches import router as matches_router
from app.routers.scores import router as scores_router


__all__ = [
    "root_router",
    "matches_router",
    "scores_router"
]