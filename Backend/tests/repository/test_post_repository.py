"""app/repository/post_repository.py 함수 테스트."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.repository import post_repository


def test_create_and_get_post(db_session: Session) -> None:
    """게시글을 생성하면 동일한 ID로 조회할 수 있다."""
    now = datetime.now(UTC)
    created = post_repository.create_post(
        db_session,
        id="test-id-1",
        title="제목",
        content="본문",
        author="작성자",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )
    assert created.id == "test-id-1"

    fetched = post_repository.get_post_by_id(db_session, "test-id-1")
    assert fetched is not None
    assert fetched.title == "제목"
    assert fetched.view_count == 0


def test_get_post_by_id_returns_none_when_missing(db_session: Session) -> None:
    """존재하지 않는 ID는 None을 반환한다."""
    assert post_repository.get_post_by_id(db_session, "no-such-id") is None


def test_list_and_count_posts(db_session: Session) -> None:
    """게시글 목록과 전체 개수를 조회할 수 있다."""
    now = datetime.now(UTC)
    for i in range(3):
        post_repository.create_post(
            db_session,
            id=f"id-{i}",
            title=f"제목{i}",
            content="본문",
            author="작성자",
            password_hash="hashed",
            created_at=now,
            updated_at=now,
        )

    assert post_repository.count_posts(db_session) == 3
    posts = post_repository.list_posts(db_session, page=1, page_size=10)
    assert len(posts) == 3


def test_update_post(db_session: Session) -> None:
    """게시글 내용을 수정할 수 있다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="update-id",
        title="원본",
        content="원본 본문",
        author="작성자",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    updated = post_repository.update_post(
        db_session,
        post_id="update-id",
        title="수정됨",
        content="수정된 본문",
        author="작성자",
        updated_at=datetime.now(UTC),
    )

    assert updated is not None
    assert updated.title == "수정됨"
    assert updated.content == "수정된 본문"


def test_delete_post(db_session: Session) -> None:
    """게시글을 삭제할 수 있다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="delete-id",
        title="제목",
        content="본문",
        author="작성자",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    assert post_repository.delete_post(db_session, "delete-id") is True
    assert post_repository.get_post_by_id(db_session, "delete-id") is None
    assert post_repository.delete_post(db_session, "delete-id") is False


def test_increment_view_count(db_session: Session) -> None:
    """조회수가 1씩 증가한다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="view-id",
        title="제목",
        content="본문",
        author="작성자",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    post_repository.increment_view_count(db_session, "view-id")
    fetched = post_repository.get_post_by_id(db_session, "view-id")
    assert fetched is not None
    assert fetched.view_count == 1


def test_list_posts_search_by_title(db_session: Session) -> None:
    """search_type='title'이면 제목에 keyword가 포함된 게시글만 조회된다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="t1",
        title="파이썬 공부",
        content="본문",
        author="alice",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )
    post_repository.create_post(
        db_session,
        id="t2",
        title="자바스크립트 공부",
        content="본문",
        author="bob",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    posts = post_repository.list_posts(
        db_session, page=1, page_size=10, keyword="파이썬", search_type="title"
    )
    assert [p.id for p in posts] == ["t1"]
    assert post_repository.count_posts(db_session, keyword="파이썬", search_type="title") == 1


def test_list_posts_search_by_author(db_session: Session) -> None:
    """search_type='author'이면 작성자에 keyword가 포함된 게시글만 조회된다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="a1",
        title="글1",
        content="본문",
        author="alice",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )
    post_repository.create_post(
        db_session,
        id="a2",
        title="글2",
        content="본문",
        author="bob",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    posts = post_repository.list_posts(
        db_session, page=1, page_size=10, keyword="alice", search_type="author"
    )
    assert [p.id for p in posts] == ["a1"]


def test_list_posts_search_both(db_session: Session) -> None:
    """search_type='both'이면 제목 또는 작성자 중 하나라도 일치하면 조회된다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="b1",
        title="검색어 포함 제목",
        content="본문",
        author="carol",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )
    post_repository.create_post(
        db_session,
        id="b2",
        title="상관없는 제목",
        content="본문",
        author="검색어작성자",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )
    post_repository.create_post(
        db_session,
        id="b3",
        title="무관한 글",
        content="본문",
        author="dave",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    posts = post_repository.list_posts(
        db_session, page=1, page_size=10, keyword="검색어", search_type="both"
    )
    assert {p.id for p in posts} == {"b1", "b2"}


def test_get_password_hash(db_session: Session) -> None:
    """비밀번호 해시만 별도로 조회할 수 있다."""
    now = datetime.now(UTC)
    post_repository.create_post(
        db_session,
        id="pw-id",
        title="제목",
        content="본문",
        author="작성자",
        password_hash="hashed-value",
        created_at=now,
        updated_at=now,
    )

    assert post_repository.get_password_hash(db_session, "pw-id") == "hashed-value"
    assert post_repository.get_password_hash(db_session, "no-such-id") is None
