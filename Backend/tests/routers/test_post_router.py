"""app/routers/post.py API 엔드포인트 테스트."""

from fastapi.testclient import TestClient


def test_create_and_get_post(client: TestClient) -> None:
    """게시글 작성 후 상세 조회가 가능하며 응답에 비밀번호가 노출되지 않는다."""
    response = client.post(
        "/api/posts",
        json={"title": "제목", "content": "본문", "author": "작성자", "password": "1234"},
    )
    assert response.status_code == 201
    body = response.json()
    assert "password" not in body
    post_id = body["id"]

    response = client.get(f"/api/posts/{post_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "제목"


def test_get_post_not_found_returns_404(client: TestClient) -> None:
    """존재하지 않는 게시글 조회 시 404를 반환한다."""
    response = client.get("/api/posts/nonexistent-id")
    assert response.status_code == 404


def test_update_requires_correct_password(client: TestClient) -> None:
    """비밀번호가 틀리면 수정 요청이 403으로 거부된다."""
    create = client.post(
        "/api/posts",
        json={"title": "제목", "content": "본문", "author": "작성자", "password": "1234"},
    )
    post_id = create.json()["id"]

    response = client.put(
        f"/api/posts/{post_id}",
        json={"title": "수정", "content": "수정본문", "author": "작성자", "password": "wrong"},
    )
    assert response.status_code == 403


def test_update_with_correct_password(client: TestClient) -> None:
    """비밀번호가 맞으면 게시글이 수정된다."""
    create = client.post(
        "/api/posts",
        json={"title": "제목", "content": "본문", "author": "작성자", "password": "1234"},
    )
    post_id = create.json()["id"]

    response = client.put(
        f"/api/posts/{post_id}",
        json={"title": "수정됨", "content": "수정본문", "author": "작성자", "password": "1234"},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "수정됨"


def test_delete_requires_correct_password(client: TestClient) -> None:
    """비밀번호가 틀리면 삭제 요청이 403으로 거부된다."""
    create = client.post(
        "/api/posts",
        json={"title": "제목", "content": "본문", "author": "작성자", "password": "1234"},
    )
    post_id = create.json()["id"]

    response = client.request("DELETE", f"/api/posts/{post_id}", json={"password": "wrong"})
    assert response.status_code == 403


def test_delete_with_correct_password(client: TestClient) -> None:
    """비밀번호가 맞으면 게시글이 삭제된다."""
    create = client.post(
        "/api/posts",
        json={"title": "제목", "content": "본문", "author": "작성자", "password": "1234"},
    )
    post_id = create.json()["id"]

    response = client.request("DELETE", f"/api/posts/{post_id}", json={"password": "1234"})
    assert response.status_code == 204

    response = client.get(f"/api/posts/{post_id}")
    assert response.status_code == 404


def test_search_posts_by_title(client: TestClient) -> None:
    """keyword와 search_type=title로 제목 검색이 동작한다."""
    client.post(
        "/api/posts",
        json={"title": "파이썬 스터디", "content": "본문", "author": "alice", "password": "1234"},
    )
    client.post(
        "/api/posts",
        json={"title": "자바 스터디", "content": "본문", "author": "bob", "password": "1234"},
    )

    response = client.get("/api/posts?keyword=파이썬&search_type=title")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "파이썬 스터디"


def test_search_posts_by_author(client: TestClient) -> None:
    """keyword와 search_type=author로 작성자 검색이 동작한다."""
    client.post(
        "/api/posts",
        json={"title": "글1", "content": "본문", "author": "alice", "password": "1234"},
    )
    client.post(
        "/api/posts",
        json={"title": "글2", "content": "본문", "author": "bob", "password": "1234"},
    )

    response = client.get("/api/posts?keyword=bob&search_type=author")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["author"] == "bob"


def test_list_posts_returns_pagination_meta(client: TestClient) -> None:
    """목록 조회 응답에 페이지네이션 정보가 포함된다."""
    for i in range(12):
        client.post(
            "/api/posts",
            json={"title": f"제목{i}", "content": "본문", "author": "작성자", "password": "1234"},
        )

    response = client.get("/api/posts?page=1")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 12
    assert body["page"] == 1
    assert body["page_size"] == 10
    assert body["total_pages"] == 2
    assert len(body["items"]) == 10
