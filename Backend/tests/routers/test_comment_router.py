"""app/routers/comment.py API 엔드포인트 테스트."""

from fastapi.testclient import TestClient


def _create_post(client: TestClient) -> str:
    response = client.post(
        "/api/posts",
        json={"title": "제목", "content": "본문", "author": "작성자", "password": "1234"},
    )
    return response.json()["id"]


def test_create_and_list_comments(client: TestClient) -> None:
    """댓글 작성 후 목록 조회 시 응답에 비밀번호가 노출되지 않는다."""
    post_id = _create_post(client)

    response = client.post(
        f"/api/posts/{post_id}/comments",
        json={"nickname": "닉네임", "content": "댓글 내용", "password": "1234"},
    )
    assert response.status_code == 201
    body = response.json()
    assert "password" not in body
    assert body["nickname"] == "닉네임"
    assert body["replies"] == []

    response = client.get(f"/api/posts/{post_id}/comments")
    assert response.status_code == 200
    comments = response.json()
    assert len(comments) == 1
    assert comments[0]["content"] == "댓글 내용"


def test_create_comment_post_not_found_returns_404(client: TestClient) -> None:
    """존재하지 않는 게시글에 댓글을 달면 404를 반환한다."""
    response = client.post(
        "/api/posts/nonexistent/comments",
        json={"nickname": "닉네임", "content": "댓글", "password": "1234"},
    )
    assert response.status_code == 404


def test_create_reply_nested_in_response(client: TestClient) -> None:
    """대댓글을 달면 목록 조회 시 원댓글의 replies 안에 중첩되어 나온다."""
    post_id = _create_post(client)
    root = client.post(
        f"/api/posts/{post_id}/comments",
        json={"nickname": "a", "content": "댓글", "password": "1234"},
    ).json()

    reply = client.post(
        f"/api/posts/{post_id}/comments",
        json={
            "nickname": "b",
            "content": "대댓글",
            "password": "1234",
            "parent_id": root["id"],
        },
    )
    assert reply.status_code == 201
    assert reply.json()["parent_id"] == root["id"]

    comments = client.get(f"/api/posts/{post_id}/comments").json()
    assert len(comments) == 1
    assert len(comments[0]["replies"]) == 1
    assert comments[0]["replies"][0]["content"] == "대댓글"


def test_create_reply_parent_not_found_returns_404(client: TestClient) -> None:
    """존재하지 않는 원댓글에 대댓글을 달면 404를 반환한다."""
    post_id = _create_post(client)
    response = client.post(
        f"/api/posts/{post_id}/comments",
        json={
            "nickname": "b",
            "content": "대댓글",
            "password": "1234",
            "parent_id": "nonexistent",
        },
    )
    assert response.status_code == 404


def test_delete_requires_correct_password(client: TestClient) -> None:
    """비밀번호가 틀리면 삭제 요청이 403으로 거부된다."""
    post_id = _create_post(client)
    comment = client.post(
        f"/api/posts/{post_id}/comments",
        json={"nickname": "a", "content": "댓글", "password": "1234"},
    ).json()

    response = client.request(
        "DELETE",
        f"/api/posts/{post_id}/comments/{comment['id']}",
        json={"password": "wrong"},
    )
    assert response.status_code == 403


def test_delete_with_correct_password_removes_comment(client: TestClient) -> None:
    """비밀번호가 맞으면 댓글이 삭제된다."""
    post_id = _create_post(client)
    comment = client.post(
        f"/api/posts/{post_id}/comments",
        json={"nickname": "a", "content": "댓글", "password": "1234"},
    ).json()

    response = client.request(
        "DELETE",
        f"/api/posts/{post_id}/comments/{comment['id']}",
        json={"password": "1234"},
    )
    assert response.status_code == 204

    comments = client.get(f"/api/posts/{post_id}/comments").json()
    assert comments == []


def test_delete_not_found_returns_404(client: TestClient) -> None:
    """존재하지 않는 댓글을 삭제하려 하면 404를 반환한다."""
    post_id = _create_post(client)
    response = client.request(
        "DELETE",
        f"/api/posts/{post_id}/comments/nonexistent",
        json={"password": "1234"},
    )
    assert response.status_code == 404


def test_delete_root_comment_cascades_to_replies(client: TestClient) -> None:
    """최상위 댓글을 삭제하면 대댓글도 함께 사라진다."""
    post_id = _create_post(client)
    root = client.post(
        f"/api/posts/{post_id}/comments",
        json={"nickname": "a", "content": "댓글", "password": "1234"},
    ).json()
    client.post(
        f"/api/posts/{post_id}/comments",
        json={
            "nickname": "b",
            "content": "대댓글",
            "password": "1234",
            "parent_id": root["id"],
        },
    )

    response = client.request(
        "DELETE",
        f"/api/posts/{post_id}/comments/{root['id']}",
        json={"password": "1234"},
    )
    assert response.status_code == 204

    comments = client.get(f"/api/posts/{post_id}/comments").json()
    assert comments == []
