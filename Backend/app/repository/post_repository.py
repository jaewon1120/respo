"""게시글 DB 접근 계층.

모든 데이터 처리는 이 파일에서만 한다 (다른 계층에서 직접 DB에 접근하지 않는다).

이중 표기 규칙:
- 기본값은 raw SQL(text())을 사용해 실제 SQL 문을 직접 실행한다.
- 각 SQL 바로 아래에 동일한 동작을 하는 SQLAlchemy ORM 구문을 주석으로 병기한다.
- SQL과 ORM은 완전히 동일한 결과를 반환해야 하며, 둘 중 하나만 활성화해도
  게시판이 정상 동작해야 한다. ORM으로 전환하려면 SQL 블록을 주석 처리하고
  ORM 블록의 주석을 해제한다.
"""

from datetime import datetime
from typing import Literal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.post import Post

SearchType = Literal["title", "author", "both"]


def _search_where_clause(search_type: SearchType) -> str:
    """검색 타입에 맞는 WHERE 절 문자열을 반환한다. keyword 값 자체는 바인드 파라미터로만 전달한다."""
    if search_type == "author":
        return "WHERE author LIKE :keyword"
    if search_type == "title":
        return "WHERE title LIKE :keyword"
    return "WHERE title LIKE :keyword OR author LIKE :keyword"


def create_post(
    db: Session,
    *,
    id: str,
    title: str,
    content: str,
    author: str,
    password_hash: str,
    created_at: datetime,
    updated_at: datetime,
) -> Post:
    """게시글을 새로 저장한다. id/created_at/updated_at은 상위 계층에서 생성해 전달한다."""
    # --- SQL ---
    db.execute(
        text(
            """
            INSERT INTO posts (id, title, content, author, password_hash, view_count, created_at, updated_at)
            VALUES (:id, :title, :content, :author, :password_hash, 0, :created_at, :updated_at)
            """
        ),
        {
            "id": id,
            "title": title,
            "content": content,
            "author": author,
            "password_hash": password_hash,
            "created_at": created_at,
            "updated_at": updated_at,
        },
    )
    db.commit()
    # --- ORM ---
    # post = Post(
    #     id=id,
    #     title=title,
    #     content=content,
    #     author=author,
    #     password_hash=password_hash,
    #     view_count=0,
    #     created_at=created_at,
    #     updated_at=updated_at,
    # )
    # db.add(post)
    # db.commit()
    # db.refresh(post)
    # return post

    return Post(
        id=id,
        title=title,
        content=content,
        author=author,
        password_hash=password_hash,
        view_count=0,
        created_at=created_at,
        updated_at=updated_at,
    )


def get_post_by_id(db: Session, post_id: str) -> Post | None:
    """ID로 게시글 한 건을 조회한다. 없으면 None을 반환한다."""
    # --- SQL ---
    row = db.execute(
        text("SELECT * FROM posts WHERE id = :id"),
        {"id": post_id},
    ).mappings().first()
    # --- ORM ---
    # row = db.get(Post, post_id)
    # return row

    return Post(**dict(row)) if row is not None else None


def get_password_hash(db: Session, post_id: str) -> str | None:
    """비밀번호 검증을 위해 저장된 해시값만 조회한다."""
    # --- SQL ---
    row = db.execute(
        text("SELECT password_hash FROM posts WHERE id = :id"),
        {"id": post_id},
    ).first()
    # --- ORM ---
    # row = db.query(Post.password_hash).filter(Post.id == post_id).first()

    return row[0] if row is not None else None


def list_posts(
    db: Session,
    *,
    page: int,
    page_size: int,
    keyword: str | None = None,
    search_type: SearchType = "title",
) -> list[Post]:
    """게시글 목록을 최신순으로 페이지 단위 조회한다.

    keyword가 주어지면 search_type(title/author/both)에 따라 제목·작성자를 LIKE 검색한다.
    """
    offset = (page - 1) * page_size
    where_clause = _search_where_clause(search_type) if keyword else ""
    like_pattern = f"%{keyword}%" if keyword else None

    # --- SQL ---
    rows = db.execute(
        text(
            f"""
            SELECT * FROM posts
            {where_clause}
            ORDER BY created_at DESC
            LIMIT :limit OFFSET :offset
            """
        ),
        {"limit": page_size, "offset": offset, "keyword": like_pattern},
    ).mappings().all()
    # --- ORM ---
    # from sqlalchemy import or_
    # query = db.query(Post)
    # if keyword:
    #     if search_type == "author":
    #         query = query.filter(Post.author.like(like_pattern))
    #     elif search_type == "title":
    #         query = query.filter(Post.title.like(like_pattern))
    #     else:
    #         query = query.filter(
    #             or_(Post.title.like(like_pattern), Post.author.like(like_pattern))
    #         )
    # rows = query.order_by(Post.created_at.desc()).limit(page_size).offset(offset).all()
    # return rows

    return [Post(**dict(row)) for row in rows]


def count_posts(
    db: Session,
    *,
    keyword: str | None = None,
    search_type: SearchType = "title",
) -> int:
    """전체 게시글 수를 조회한다. keyword가 주어지면 검색 결과 개수를 반환한다."""
    where_clause = _search_where_clause(search_type) if keyword else ""
    like_pattern = f"%{keyword}%" if keyword else None

    # --- SQL ---
    total = db.execute(
        text(f"SELECT COUNT(*) FROM posts {where_clause}"),
        {"keyword": like_pattern},
    ).scalar_one()
    # --- ORM ---
    # from sqlalchemy import func, or_
    # query = db.query(func.count(Post.id))
    # if keyword:
    #     if search_type == "author":
    #         query = query.filter(Post.author.like(like_pattern))
    #     elif search_type == "title":
    #         query = query.filter(Post.title.like(like_pattern))
    #     else:
    #         query = query.filter(
    #             or_(Post.title.like(like_pattern), Post.author.like(like_pattern))
    #         )
    # total = query.scalar()

    return int(total)


def update_post(
    db: Session,
    *,
    post_id: str,
    title: str,
    content: str,
    author: str,
    updated_at: datetime,
) -> Post | None:
    """게시글 내용을 수정한다. 비밀번호 검증은 상위(services) 계층에서 수행한다."""
    # --- SQL ---
    db.execute(
        text(
            """
            UPDATE posts
            SET title = :title, content = :content, author = :author, updated_at = :updated_at
            WHERE id = :id
            """
        ),
        {
            "title": title,
            "content": content,
            "author": author,
            "updated_at": updated_at,
            "id": post_id,
        },
    )
    db.commit()
    # --- ORM ---
    # post = db.get(Post, post_id)
    # if post is None:
    #     return None
    # post.title = title
    # post.content = content
    # post.author = author
    # post.updated_at = updated_at
    # db.commit()
    # db.refresh(post)
    # return post

    return get_post_by_id(db, post_id)


def delete_post(db: Session, post_id: str) -> bool:
    """게시글을 삭제한다. 비밀번호 검증은 상위(services) 계층에서 수행한다.

    삭제된 행이 있으면 True, 없으면 False를 반환한다.
    """
    # --- SQL ---
    result = db.execute(text("DELETE FROM posts WHERE id = :id"), {"id": post_id})
    db.commit()
    deleted = result.rowcount > 0
    # --- ORM ---
    # post = db.get(Post, post_id)
    # if post is None:
    #     deleted = False
    # else:
    #     db.delete(post)
    #     db.commit()
    #     deleted = True

    return deleted


def increment_view_count(db: Session, post_id: str) -> None:
    """조회수를 1 증가시킨다."""
    # --- SQL ---
    db.execute(
        text("UPDATE posts SET view_count = view_count + 1 WHERE id = :id"),
        {"id": post_id},
    )
    db.commit()
    # --- ORM ---
    # post = db.get(Post, post_id)
    # if post is not None:
    #     post.view_count += 1
    #     db.commit()
