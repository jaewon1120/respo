"""app/services/comment_service.py 함수 테스트."""

import pytest
from sqlalchemy.orm import Session

from app.schemas.comment import CommentCreate
from app.schemas.post import PostCreate
from app.services import comment_service, post_service


def _create_post(db: Session) -> str:
    post = post_service.create_post(
        db, PostCreate(title="제목", content="본문", author="작성자", password="1234")
    )
    return post.id


def test_create_comment(db_session: Session) -> None:
    """댓글을 작성하면 UUID id와 작성 시각이 채워진다."""
    post_id = _create_post(db_session)
    comment = comment_service.create_comment(
        db_session,
        post_id,
        CommentCreate(nickname="닉네임", content="댓글", password="1234"),
    )

    assert comment.id
    assert comment.post_id == post_id
    assert comment.parent_id is None
    assert comment.created_at is not None


def test_create_comment_post_not_found(db_session: Session) -> None:
    """존재하지 않는 게시글에는 댓글을 달 수 없다."""
    with pytest.raises(comment_service.PostNotFoundError):
        comment_service.create_comment(
            db_session,
            "nonexistent",
            CommentCreate(nickname="닉네임", content="댓글", password="1234"),
        )


def test_create_reply(db_session: Session) -> None:
    """parent_id를 주면 대댓글이 만들어진다."""
    post_id = _create_post(db_session)
    root = comment_service.create_comment(
        db_session, post_id, CommentCreate(nickname="a", content="댓글", password="1234")
    )
    reply = comment_service.create_comment(
        db_session,
        post_id,
        CommentCreate(nickname="b", content="대댓글", password="1234", parent_id=root.id),
    )

    assert reply.parent_id == root.id


def test_create_reply_parent_not_found(db_session: Session) -> None:
    """존재하지 않는 원댓글에는 대댓글을 달 수 없다."""
    post_id = _create_post(db_session)
    with pytest.raises(comment_service.CommentNotFoundError):
        comment_service.create_comment(
            db_session,
            post_id,
            CommentCreate(
                nickname="b", content="대댓글", password="1234", parent_id="nonexistent"
            ),
        )


def test_list_comments_builds_nested_tree(db_session: Session) -> None:
    """댓글 목록이 대댓글(무한 중첩)까지 트리 구조로 조회된다."""
    post_id = _create_post(db_session)
    root = comment_service.create_comment(
        db_session, post_id, CommentCreate(nickname="a", content="댓글", password="1234")
    )
    reply = comment_service.create_comment(
        db_session,
        post_id,
        CommentCreate(nickname="b", content="대댓글", password="1234", parent_id=root.id),
    )
    comment_service.create_comment(
        db_session,
        post_id,
        CommentCreate(
            nickname="c", content="대대댓글", password="1234", parent_id=reply.id
        ),
    )
    comment_service.create_comment(
        db_session, post_id, CommentCreate(nickname="d", content="다른 댓글", password="1234")
    )

    tree = comment_service.list_comments(db_session, post_id)

    assert len(tree) == 2  # 최상위 댓글 2개(root, 다른 댓글)
    assert tree[0].id == root.id
    assert len(tree[0].replies) == 1
    assert tree[0].replies[0].id == reply.id
    assert len(tree[0].replies[0].replies) == 1
    assert tree[1].content == "다른 댓글"


def test_delete_comment_wrong_password(db_session: Session) -> None:
    """비밀번호가 틀리면 삭제 시 예외가 발생한다."""
    post_id = _create_post(db_session)
    comment = comment_service.create_comment(
        db_session, post_id, CommentCreate(nickname="a", content="댓글", password="1234")
    )

    with pytest.raises(comment_service.PasswordMismatchError):
        comment_service.delete_comment(db_session, comment.id, "wrong")


def test_delete_comment_correct_password_cascades_to_replies(db_session: Session) -> None:
    """비밀번호가 맞으면 댓글과 그 대댓글이 함께 삭제된다."""
    post_id = _create_post(db_session)
    root = comment_service.create_comment(
        db_session, post_id, CommentCreate(nickname="a", content="댓글", password="1234")
    )
    reply = comment_service.create_comment(
        db_session,
        post_id,
        CommentCreate(nickname="b", content="대댓글", password="1234", parent_id=root.id),
    )

    comment_service.delete_comment(db_session, root.id, "1234")

    tree = comment_service.list_comments(db_session, post_id)
    remaining_ids = {c.id for c in tree}
    assert root.id not in remaining_ids
    assert reply.id not in remaining_ids


def test_delete_comment_not_found(db_session: Session) -> None:
    """존재하지 않는 댓글을 삭제하려 하면 예외가 발생한다."""
    with pytest.raises(comment_service.CommentNotFoundError):
        comment_service.delete_comment(db_session, "nonexistent", "1234")
