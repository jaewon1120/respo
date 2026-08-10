# Backend

FastAPI + SQLAlchemy + SQLite 기반 게시판 API. 전체 프로젝트 개요는 [루트 README](../README.md), 규칙은 [CLAUDE.md](../CLAUDE.md) 참고.

## 환경 격리

- Python 3.13, [uv](https://docs.astral.sh/uv/)로 `.venv/`에 격리 (pip/전역 설치 사용 안 함)
- 모든 명령은 `uv run`을 거쳐 실행

```bash
uv sync              # 의존성 설치 (최초 1회, 이미 uv add로 설치되어 있다면 생략 가능)
uv run which python  # .venv/Scripts/python (Windows) 이 나와야 정상
```

## 실행

```bash
uv run uvicorn app.main:app --reload --port 8000
```

브라우저에서 직접 접속하지 않고, 루트의 Nginx(`nginx/dev.conf` 또는 `prod.conf`)를 통해 `/api`로 프록시됩니다.

## 테스트

```bash
uv run pytest -q
```

- `tests/conftest.py`가 실제 `data/board.db` 대신 임시 인메모리 SQLite를 사용하도록 `get_db` 의존성을 오버라이드합니다.
- 계층별 테스트: `tests/repository/`, `tests/services/`, `tests/routers/`

## 디렉터리 구조

```
app/
├── main.py                      # FastAPI 진입점
├── database.py                  # SQLAlchemy 엔진/세션
├── storage.py                   # DB 파일 경로 전담 모듈
├── models/post.py                # ORM 모델
├── schemas/post.py               # Pydantic 요청/응답 스키마
├── repository/post_repository.py # DB 접근 (raw SQL 활성 + ORM 주석 병기)
├── services/
│   ├── post_service.py           # 비즈니스 로직 (비밀번호 검증, 페이지네이션, 검색)
│   └── security.py               # 비밀번호 해시 (stdlib PBKDF2 + salt)
└── routers/post.py               # /api/posts 엔드포인트
```

## 데이터 접근 규칙

- 모든 DB 쿼리는 `app/repository/`에서만 실행합니다.
- 각 함수는 raw SQL(`text()`, 기본 활성)과 SQLAlchemy ORM(주석 처리)을 1:1로 병기합니다. 필요 시 SQL 블록을 주석 처리하고 ORM 블록의 주석을 해제하면 동일하게 동작합니다.
- DB 파일 경로(`data/board.db`)는 `app/storage.py`에서만 계산합니다.

## 비밀번호

- `app/services/security.py`: `hashlib.pbkdf2_hmac` + `secrets.token_hex` salt (외부 패키지 없이 stdlib만 사용)
- API 응답(`PostResponse`)에는 비밀번호/해시가 포함되지 않습니다.
