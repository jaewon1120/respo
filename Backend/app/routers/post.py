"""게시글 API 엔드포인트."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.repository.post_repository import SearchType
from app.schemas.post import (
    PostCreate,
    PostDelete,
    PostListResponse,
    PostResponse,
    PostUpdate,
)
from app.services import post_service

router = APIRouter(prefix="/api/posts", tags=["posts"])


@router.get("", response_model=PostListResponse)
def get_posts(
    page: int = Query(default=1, ge=1),
    keyword: str | None = Query(default=None, min_length=1, max_length=100),
    search_type: SearchType = Query(default="title"),
    db: Session = Depends(get_db),
) -> PostListResponse:
    """게시글 목록을 10개 단위 페이지로 조회한다. keyword가 있으면 제목/작성자로 검색한다."""
    posts, total, total_pages = post_service.list_posts(
        db, page, keyword=keyword, search_type=search_type
    )
    return PostListResponse(
        items=[PostResponse.model_validate(post) for post in posts],
        total=total,
        page=page,
        page_size=post_service.PAGE_SIZE,
        total_pages=total_pages,
    )


@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: str, db: Session = Depends(get_db)) -> PostResponse:
    """게시글 상세를 조회한다 (조회수 1 증가)."""
    try:
        post = post_service.get_post(db, post_id)
    except post_service.PostNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="게시글을 찾을 수 없습니다."
        ) from exc
    return PostResponse.model_validate(post)


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(data: PostCreate, db: Session = Depends(get_db)) -> PostResponse:
    """게시글을 작성한다 (비밀번호 필수)."""
    post = post_service.create_post(db, data)
    return PostResponse.model_validate(post)


@router.put("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: str, data: PostUpdate, db: Session = Depends(get_db)
) -> PostResponse:
    """비밀번호가 일치하면 게시글을 수정한다."""
    try:
        post = post_service.update_post(db, post_id, data)
    except post_service.PostNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="게시글을 찾을 수 없습니다."
        ) from exc
    except post_service.PasswordMismatchError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="비밀번호가 일치하지 않습니다."
        ) from exc
    return PostResponse.model_validate(post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: str, data: PostDelete, db: Session = Depends(get_db)) -> None:
    """비밀번호가 일치하면 게시글을 삭제한다."""
    try:
        post_service.delete_post(db, post_id, data.password)
    except post_service.PostNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="게시글을 찾을 수 없습니다."
        ) from exc
    except post_service.PasswordMismatchError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="비밀번호가 일치하지 않습니다."
        ) from exc
