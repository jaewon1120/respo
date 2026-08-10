"""댓글 비즈니스 로직. 비밀번호 검증과 댓글 트리 구성을 담당한다."""

import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.repository import comment_repository, post_repository
from app.schemas.comment import CommentCreate, CommentResponse
from app.services.security import hash_password, verify_password


class PostNotFoundError(Exception):
    """게시글을 찾을 수 없을 때 발생한다."""


class CommentNotFoundError(Exception):
    """댓글(또는 대댓글의 원댓글)을 찾을 수 없을 때 발생한다."""


class PasswordMismatchError(Exception):
    """비밀번호가 일치하지 않을 때 발생한다."""


def create_comment(db: Session, post_id: str, data: CommentCreate) -> Comment:
    """댓글 또는 대댓글을 작성한다. id와 작성 시각은 서버에서 생성한다."""
    if post_repository.get_post_by_id(db, post_id) is None:
        raise PostNotFoundError(post_id)
    if data.parent_id is not None and comment_repository.get_comment_by_id(
        db, data.parent_id
    ) is None:
        raise CommentNotFoundError(data.parent_id)

    return comment_repository.create_comment(
        db,
        id=str(uuid.uuid4()),
        post_id=post_id,
        parent_id=data.parent_id,
        nickname=data.nickname,
        content=data.content,
        password_hash=hash_password(data.password),
        created_at=datetime.now(UTC),
    )


def list_comments(db: Session, post_id: str) -> list[CommentResponse]:
    """게시글의 댓글을 대댓글까지 트리 구조로 조회한다 (작성순).

    repository에서 부모보다 자식이 먼저 만들어질 수 없으므로(부모 id가 있어야
    대댓글을 달 수 있다), 작성순으로 순회하면 자식을 만나기 전에 항상 부모가
    먼저 처리되어 있다.
    """
    flat = comment_repository.list_comments_by_post(db, post_id)
    by_id: dict[str, CommentResponse] = {
        comment.id: CommentResponse.model_validate(comment) for comment in flat
    }
    roots: list[CommentResponse] = []
    for comment in flat:
        node = by_id[comment.id]
        if comment.parent_id is not None and comment.parent_id in by_id:
            by_id[comment.parent_id].replies.append(node)
        else:
            roots.append(node)
    return roots


def delete_comment(db: Session, comment_id: str, password: str) -> None:
    """비밀번호가 일치할 때만 댓글을 삭제한다. 대댓글이 있으면 함께 삭제된다."""
    password_hash = comment_repository.get_password_hash(db, comment_id)
    if password_hash is None:
        raise CommentNotFoundError(comment_id)
    if not verify_password(password, password_hash):
        raise PasswordMismatchError(comment_id)

    comment_repository.delete_comment_cascade(db, comment_id)
