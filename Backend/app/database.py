"""SQLAlchemy 엔진과 세션을 정의한다. DB 파일 경로는 storage.py에서만 가져온다."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.storage import DB_PATH, ensure_data_dir

ensure_data_dir()
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """모든 ORM 모델의 공통 베이스 클래스."""


def get_db() -> Generator[Session, None, None]:
    """요청 단위 DB 세션을 생성하고, 요청이 끝나면 닫는다."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """정의된 테이블이 없으면 생성한다."""
    Base.metadata.create_all(bind=engine)
