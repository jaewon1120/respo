"""댓글 요청/응답 Pydantic 스키마. API 요청/응답 유효성 검사를 담당한다."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CommentCreate(BaseModel):
    """댓글(또는 대댓글) 작성 요청. parent_id가 있으면 그 댓글의 대댓글이다."""

    nickname: str = Field(min_length=1, max_length=50)
    content: str = Field(min_length=1)
    password: str = Field(min_length=1)
    parent_id: str | None = None


class CommentDelete(BaseModel):
    """댓글 삭제 요청. 비밀번호가 일치해야 삭제할 수 있다."""

    password: str = Field(min_length=1)


class CommentResponse(BaseModel):
    """댓글 응답. 비밀번호(해시)는 포함하지 않는다.

    replies는 이 댓글에 달린 대댓글(및 그 아래로 무한 중첩) 목록이며,
    서비스 계층(comment_service.list_comments)에서 평평한 목록을 트리로 구성해 채운다.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    post_id: str
    parent_id: str | None
    nickname: str
    content: str
    created_at: datetime
    replies: list["CommentResponse"] = Field(default_factory=list)
