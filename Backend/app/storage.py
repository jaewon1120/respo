"""파일 시스템 경로를 전담하는 모듈.

DB 파일 등 애플리케이션이 사용하는 실제 파일 경로는 이 모듈에서만 정의/계산한다.
다른 모듈(database.py 등)은 경로를 직접 계산하지 않고 이 모듈이 제공하는
상수/함수만 사용한다. 실제 파일 바이트 읽기/쓰기는 SQLAlchemy 엔진이 담당하므로,
이 모듈은 "어떤 경로를 쓸지"와 "그 경로가 존재하도록 보장하는 것"까지만 책임진다.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "board.db"


def ensure_data_dir() -> Path:
    """data 디렉터리가 없으면 생성하고 경로를 반환한다."""
    DATA_DIR.mkdir(exist_ok=True)
    return DATA_DIR
