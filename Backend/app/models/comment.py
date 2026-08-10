"""댓글 ORM 모델. DB 테이블 구조를 정의한다."""

from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Comment(Base):
    """게시글 댓글 테이블. 대댓글은 parent_id로 같은 테이블을 자기참조한다(무한 중첩 허용).

    password_hash는 비밀번호 검증 전용 컬럼으로, API 응답에는 절대 포함하지 않는다
    (app/schemas/comment.py의 CommentResponse 참고).
    """

    __tablename__ = "comments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    post_id: Mapped[str] = mapped_column(String(36), ForeignKey("posts.id"), nullable=False)
    parent_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("comments.id"), nullable=True
    )
    nickname: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
