"""app/services/post_service.py 함수 테스트."""

import pytest
from sqlalchemy.orm import Session

from app.schemas.post import PostCreate, PostUpdate
from app.services import post_service


def test_create_post(db_session: Session) -> None:
    """게시글을 작성하면 UUID id와 생성 시각이 채워진다."""
    data = PostCreate(title="제목", content="본문", author="작성자", password="1234")
    post = post_service.create_post(db_session, data)

    assert post.id
    assert post.title == "제목"
    assert post.created_at is not None
    assert post.updated_at is not None


def test_get_post_increments_view_count(db_session: Session) -> None:
    """게시글 상세 조회 시 조회수가 증가한다."""
    created = post_service.create_post(
        db_session,
        PostCreate(title="제목", content="본문", author="작성자", password="1234"),
    )

    fetched = post_service.get_post(db_session, created.id)
    assert fetched.view_count == 1


def test_get_post_not_found(db_session: Session) -> None:
    """존재하지 않는 게시글을 조회하면 예외가 발생한다."""
    with pytest.raises(post_service.PostNotFoundError):
        post_service.get_post(db_session, "nonexistent")


def test_list_posts_pagination(db_session: Session) -> None:
    """페이지 크기(10개) 기준으로 전체 페이지 수가 계산된다."""
    for i in range(15):
        post_service.create_post(
            db_session,
            PostCreate(title=f"제목{i}", content="본문", author="작성자", password="1234"),
        )

    posts, total, total_pages = post_service.list_posts(db_session, page=1)
    assert total == 15
    assert total_pages == 2
    assert len(posts) == 10


def test_list_posts_with_keyword_filters_results(db_session: Session) -> None:
    """keyword를 주면 검색 결과만 반환하고 전체 개수도 그에 맞게 계산된다."""
    post_service.create_post(
        db_session,
        PostCreate(title="파이썬 튜토리얼", content="본문", author="작성자", password="1234"),
    )
    post_service.create_post(
        db_session,
        PostCreate(title="자바 튜토리얼", content="본문", author="작성자", password="1234"),
    )

    posts, total, total_pages = post_service.list_posts(
        db_session, page=1, keyword="파이썬", search_type="title"
    )
    assert total == 1
    assert total_pages == 1
    assert len(posts) == 1
    assert posts[0].title == "파이썬 튜토리얼"


def test_update_post_wrong_password(db_session: Session) -> None:
    """비밀번호가 틀리면 수정 시 예외가 발생한다."""
    post = post_service.create_post(
        db_session,
        PostCreate(title="제목", content="본문", author="작성자", password="1234"),
    )

    update_data = PostUpdate(title="새 제목", content="새 본문", author="작성자", password="wrong")
    with pytest.raises(post_service.PasswordMismatchError):
        post_service.update_post(db_session, post.id, update_data)


def test_update_post_correct_password(db_session: Session) -> None:
    """비밀번호가 맞으면 게시글이 수정된다."""
    post = post_service.create_post(
        db_session,
        PostCreate(title="제목", content="본문", author="작성자", password="1234"),
    )

    update_data = PostUpdate(title="새 제목", content="새 본문", author="작성자", password="1234")
    updated = post_service.update_post(db_session, post.id, update_data)

    assert updated.title == "새 제목"


def test_delete_post_wrong_password(db_session: Session) -> None:
    """비밀번호가 틀리면 삭제 시 예외가 발생한다."""
    post = post_service.create_post(
        db_session,
        PostCreate(title="제목", content="본문", author="작성자", password="1234"),
    )

    with pytest.raises(post_service.PasswordMismatchError):
        post_service.delete_post(db_session, post.id, "wrong")


def test_delete_post_correct_password(db_session: Session) -> None:
    """비밀번호가 맞으면 게시글이 삭제된다."""
    post = post_service.create_post(
        db_session,
        PostCreate(title="제목", content="본문", author="작성자", password="1234"),
    )

    post_service.delete_post(db_session, post.id, "1234")

    with pytest.raises(post_service.PostNotFoundError):
        post_service.get_post(db_session, post.id)
