"""app/repository/comment_repository.py 함수 테스트."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.repository import comment_repository, post_repository


def _create_post(db: Session, post_id: str = "post-1") -> None:
    now = datetime.now(UTC)
    post_repository.create_post(
        db,
        id=post_id,
        title="제목",
        content="본문",
        author="작성자",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )


def test_create_and_get_comment(db_session: Session) -> None:
    """댓글을 생성하면 동일한 ID로 조회할 수 있다."""
    _create_post(db_session)
    now = datetime.now(UTC)
    created = comment_repository.create_comment(
        db_session,
        id="comment-1",
        post_id="post-1",
        parent_id=None,
        nickname="닉네임",
        content="댓글 내용",
        password_hash="hashed",
        created_at=now,
    )
    assert created.id == "comment-1"

    fetched = comment_repository.get_comment_by_id(db_session, "comment-1")
    assert fetched is not None
    assert fetched.nickname == "닉네임"
    assert fetched.parent_id is None


def test_get_comment_by_id_returns_none_when_missing(db_session: Session) -> None:
    """존재하지 않는 ID는 None을 반환한다."""
    assert comment_repository.get_comment_by_id(db_session, "no-such-id") is None


def test_list_comments_by_post_ordered_by_created_at(db_session: Session) -> None:
    """게시글의 댓글을 작성순으로 평평하게 조회한다."""
    _create_post(db_session)
    now = datetime.now(UTC)
    comment_repository.create_comment(
        db_session,
        id="c1",
        post_id="post-1",
        parent_id=None,
        nickname="a",
        content="첫 댓글",
        password_hash="hashed",
        created_at=now,
    )
    comment_repository.create_comment(
        db_session,
        id="c2",
        post_id="post-1",
        parent_id="c1",
        nickname="b",
        content="대댓글",
        password_hash="hashed",
        created_at=now,
    )

    comments = comment_repository.list_comments_by_post(db_session, "post-1")
    assert [c.id for c in comments] == ["c1", "c2"]


def test_get_password_hash(db_session: Session) -> None:
    """비밀번호 해시만 별도로 조회할 수 있다."""
    _create_post(db_session)
    now = datetime.now(UTC)
    comment_repository.create_comment(
        db_session,
        id="pw-id",
        post_id="post-1",
        parent_id=None,
        nickname="닉네임",
        content="내용",
        password_hash="hashed-value",
        created_at=now,
    )

    assert comment_repository.get_password_hash(db_session, "pw-id") == "hashed-value"
    assert comment_repository.get_password_hash(db_session, "no-such-id") is None


def test_get_descendant_ids_returns_nested_replies(db_session: Session) -> None:
    """대댓글의 대댓글까지(무한 중첩) 전부 조회한다."""
    _create_post(db_session)
    now = datetime.now(UTC)
    comment_repository.create_comment(
        db_session, id="root", post_id="post-1", parent_id=None,
        nickname="a", content="댓글", password_hash="hashed", created_at=now,
    )
    comment_repository.create_comment(
        db_session, id="reply-1", post_id="post-1", parent_id="root",
        nickname="b", content="대댓글", password_hash="hashed", created_at=now,
    )
    comment_repository.create_comment(
        db_session, id="reply-1-1", post_id="post-1", parent_id="reply-1",
        nickname="c", content="대대댓글", password_hash="hashed", created_at=now,
    )
    # root와 무관한 댓글 - 결과에 섞이면 안 된다.
    comment_repository.create_comment(
        db_session, id="other", post_id="post-1", parent_id=None,
        nickname="d", content="다른 댓글", password_hash="hashed", created_at=now,
    )

    descendants = comment_repository.get_descendant_ids(db_session, "root")
    assert set(descendants) == {"reply-1", "reply-1-1"}


def test_delete_comment_cascade_removes_replies(db_session: Session) -> None:
    """댓글을 삭제하면 그 댓글에 달린 대댓글(및 그 아래로 전부)도 함께 삭제된다."""
    _create_post(db_session)
    now = datetime.now(UTC)
    comment_repository.create_comment(
        db_session, id="root", post_id="post-1", parent_id=None,
        nickname="a", content="댓글", password_hash="hashed", created_at=now,
    )
    comment_repository.create_comment(
        db_session, id="reply-1", post_id="post-1", parent_id="root",
        nickname="b", content="대댓글", password_hash="hashed", created_at=now,
    )
    comment_repository.create_comment(
        db_session, id="reply-1-1", post_id="post-1", parent_id="reply-1",
        nickname="c", content="대대댓글", password_hash="hashed", created_at=now,
    )

    assert comment_repository.delete_comment_cascade(db_session, "root") is True

    assert comment_repository.get_comment_by_id(db_session, "root") is None
    assert comment_repository.get_comment_by_id(db_session, "reply-1") is None
    assert comment_repository.get_comment_by_id(db_session, "reply-1-1") is None


def test_delete_comment_cascade_returns_false_when_missing(db_session: Session) -> None:
    """존재하지 않는 댓글을 삭제하려 하면 False를 반환한다."""
    assert comment_repository.delete_comment_cascade(db_session, "no-such-id") is False


def test_delete_comment_leaf_does_not_affect_siblings(db_session: Session) -> None:
    """대댓글 하나만 삭제해도 형제 대댓글이나 부모 댓글은 남아있다."""
    _create_post(db_session)
    now = datetime.now(UTC)
    comment_repository.create_comment(
        db_session, id="root", post_id="post-1", parent_id=None,
        nickname="a", content="댓글", password_hash="hashed", created_at=now,
    )
    comment_repository.create_comment(
        db_session, id="reply-1", post_id="post-1", parent_id="root",
        nickname="b", content="대댓글1", password_hash="hashed", created_at=now,
    )
    comment_repository.create_comment(
        db_session, id="reply-2", post_id="post-1", parent_id="root",
        nickname="c", content="대댓글2", password_hash="hashed", created_at=now,
    )

    comment_repository.delete_comment_cascade(db_session, "reply-1")

    assert comment_repository.get_comment_by_id(db_session, "root") is not None
    assert comment_repository.get_comment_by_id(db_session, "reply-1") is None
    assert comment_repository.get_comment_by_id(db_session, "reply-2") is not None
