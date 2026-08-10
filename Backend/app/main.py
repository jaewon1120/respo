"""FastAPI 진입점."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import comment, post


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """앱 시작 시 테이블이 없으면 생성한다."""
    init_db()
    yield


app = FastAPI(title="Web Board API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(post.router)
app.include_router(comment.router)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """헬스 체크."""
    return {"status": "ok"}
