from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.exceptions import register_auth_exception_handlers
from app.routers import root_router, scores_router, matches_router
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings


app = FastAPI(title="Tennis Scoreboard")


app.mount("/static", StaticFiles(directory="static"), name="static")


register_auth_exception_handlers(app)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(root_router)
app.include_router(scores_router)
app.include_router(matches_router)
