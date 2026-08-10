"""댓글 DB 접근 계층.

모든 데이터 처리는 이 파일에서만 한다 (다른 계층에서 직접 DB에 접근하지 않는다).

이중 표기 규칙:
- 기본값은 raw SQL(text())을 사용해 실제 SQL 문을 직접 실행한다.
- 각 SQL 바로 아래에 동일한 동작을 하는 SQLAlchemy ORM 구문을 주석으로 병기한다.
- SQL과 ORM은 완전히 동일한 결과를 반환해야 하며, 둘 중 하나만 활성화해도
  게시판이 정상 동작해야 한다. ORM으로 전환하려면 SQL 블록을 주석 처리하고
  ORM 블록의 주석을 해제한다.
"""

from datetime import datetime

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.models.comment import Comment


def create_comment(
    db: Session,
    *,
    id: str,
    post_id: str,
    parent_id: str | None,
    nickname: str,
    content: str,
    password_hash: str,
    created_at: datetime,
) -> Comment:
    """댓글을 새로 저장한다. parent_id가 있으면 대댓글이다."""
    # --- SQL ---
    db.execute(
        text(
            """
            INSERT INTO comments (id, post_id, parent_id, nickname, content, password_hash, created_at)
            VALUES (:id, :post_id, :parent_id, :nickname, :content, :password_hash, :created_at)
            """
        ),
        {
            "id": id,
            "post_id": post_id,
            "parent_id": parent_id,
            "nickname": nickname,
            "content": content,
            "password_hash": password_hash,
            "created_at": created_at,
        },
    )
    db.commit()
    # --- ORM ---
    # comment = Comment(
    #     id=id,
    #     post_id=post_id,
    #     parent_id=parent_id,
    #     nickname=nickname,
    #     content=content,
    #     password_hash=password_hash,
    #     created_at=created_at,
    # )
    # db.add(comment)
    # db.commit()
    # db.refresh(comment)
    # return comment

    return Comment(
        id=id,
        post_id=post_id,
        parent_id=parent_id,
        nickname=nickname,
        content=content,
        password_hash=password_hash,
        created_at=created_at,
    )


def get_comment_by_id(db: Session, comment_id: str) -> Comment | None:
    """ID로 댓글 한 건을 조회한다. 없으면 None을 반환한다."""
    # --- SQL ---
    row = db.execute(
        text("SELECT * FROM comments WHERE id = :id"),
        {"id": comment_id},
    ).mappings().first()
    # --- ORM ---
    # row = db.get(Comment, comment_id)
    # return row

    return Comment(**dict(row)) if row is not None else None


def get_password_hash(db: Session, comment_id: str) -> str | None:
    """비밀번호 검증을 위해 저장된 해시값만 조회한다."""
    # --- SQL ---
    row = db.execute(
        text("SELECT password_hash FROM comments WHERE id = :id"),
        {"id": comment_id},
    ).first()
    # --- ORM ---
    # row = db.query(Comment.password_hash).filter(Comment.id == comment_id).first()

    return row[0] if row is not None else None


def list_comments_by_post(db: Session, post_id: str) -> list[Comment]:
    """게시글에 달린 댓글을 대댓글까지 전부 작성순으로 평평하게 조회한다.

    트리(부모-자식) 구성은 상위(services) 계층에서 parent_id를 이용해 수행한다.
    """
    # --- SQL ---
    rows = db.execute(
        text("SELECT * FROM comments WHERE post_id = :post_id ORDER BY created_at ASC"),
        {"post_id": post_id},
    ).mappings().all()
    # --- ORM ---
    # rows = (
    #     db.query(Comment)
    #     .filter(Comment.post_id == post_id)
    #     .order_by(Comment.created_at.asc())
    #     .all()
    # )
    # return rows

    return [Comment(**dict(row)) for row in rows]


def get_descendant_ids(db: Session, comment_id: str) -> list[str]:
    """해당 댓글에 달린 모든 대댓글(그 아래로 무한 중첩된 것까지)의 id를 조회한다."""
    # --- SQL ---
    rows = db.execute(
        text(
            """
            WITH RECURSIVE descendants(id) AS (
                SELECT id FROM comments WHERE parent_id = :parent_id
                UNION ALL
                SELECT c.id FROM comments c
                JOIN descendants d ON c.parent_id = d.id
            )
            SELECT id FROM descendants
            """
        ),
        {"parent_id": comment_id},
    ).scalars().all()
    # --- ORM ---
    # ids: list[str] = []
    # frontier = [comment_id]
    # while frontier:
    #     children = [
    #         row[0]
    #         for row in db.query(Comment.id).filter(Comment.parent_id.in_(frontier)).all()
    #     ]
    #     ids.extend(children)
    #     frontier = children
    # return ids

    return list(rows)


def delete_comment_cascade(db: Session, comment_id: str) -> bool:
    """댓글을 삭제한다. 대댓글이 있으면 함께 삭제한다.

    비밀번호 검증은 상위(services) 계층에서 수행한다.
    댓글이 존재해 삭제됐으면 True, 애초에 없었으면 False를 반환한다.
    """
    target_ids = [comment_id, *get_descendant_ids(db, comment_id)]

    # --- SQL ---
    result = db.execute(
        text("DELETE FROM comments WHERE id IN :ids").bindparams(
            bindparam("ids", expanding=True)
        ),
        {"ids": target_ids},
    )
    db.commit()
    deleted = result.rowcount > 0
    # --- ORM ---
    # count = (
    #     db.query(Comment)
    #     .filter(Comment.id.in_(target_ids))
    #     .delete(synchronize_session=False)
    # )
    # db.commit()
    # deleted = count > 0

    return deleted
