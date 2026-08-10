"""게시글 비즈니스 로직. 비밀번호 검증, 페이지네이션 계산 등을 담당한다."""

import math
import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.post import Post
from app.repository import post_repository
from app.repository.post_repository import SearchType
from app.schemas.post import PostCreate, PostUpdate
from app.services.security import hash_password, verify_password

PAGE_SIZE = 10


class PostNotFoundError(Exception):
    """게시글을 찾을 수 없을 때 발생한다."""


class PasswordMismatchError(Exception):
    """비밀번호가 일치하지 않을 때 발생한다."""


def create_post(db: Session, data: PostCreate) -> Post:
    """게시글을 새로 작성한다. id와 생성/수정 시각은 서버에서 생성한다."""
    now = datetime.now(UTC)
    return post_repository.create_post(
        db,
        id=str(uuid.uuid4()),
        title=data.title,
        content=data.content,
        author=data.author,
        password_hash=hash_password(data.password),
        created_at=now,
        updated_at=now,
    )


def get_post(db: Session, post_id: str) -> Post:
    """게시글 상세를 조회하고 조회수를 1 증가시킨다."""
    post = post_repository.get_post_by_id(db, post_id)
    if post is None:
        raise PostNotFoundError(post_id)
    post_repository.increment_view_count(db, post_id)
    post.view_count += 1
    return post


def list_posts(
    db: Session,
    page: int,
    keyword: str | None = None,
    search_type: SearchType = "title",
) -> tuple[list[Post], int, int]:
    """게시글 목록을 10개 단위 페이지로 조회한다. (목록, 전체 개수, 전체 페이지 수)를 반환한다.

    keyword가 주어지면 search_type(title/author/both)에 따라 제목·작성자를 검색한다.
    """
    total = post_repository.count_posts(db, keyword=keyword, search_type=search_type)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    posts = post_repository.list_posts(
        db, page=page, page_size=PAGE_SIZE, keyword=keyword, search_type=search_type
    )
    return posts, total, total_pages


def update_post(db: Session, post_id: str, data: PostUpdate) -> Post:
    """비밀번호가 일치할 때만 게시글을 수정한다."""
    password_hash = post_repository.get_password_hash(db, post_id)
    if password_hash is None:
        raise PostNotFoundError(post_id)
    if not verify_password(data.password, password_hash):
        raise PasswordMismatchError(post_id)

    updated = post_repository.update_post(
        db,
        post_id=post_id,
        title=data.title,
        content=data.content,
        author=data.author,
        updated_at=datetime.now(UTC),
    )
    if updated is None:
        raise PostNotFoundError(post_id)
    return updated


def delete_post(db: Session, post_id: str, password: str) -> None:
    """비밀번호가 일치할 때만 게시글을 삭제한다."""
    password_hash = post_repository.get_password_hash(db, post_id)
    if password_hash is None:
        raise PostNotFoundError(post_id)
    if not verify_password(password, password_hash):
        raise PasswordMismatchError(post_id)

    post_repository.delete_post(db, post_id)
