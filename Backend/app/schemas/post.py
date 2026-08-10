"""게시글 요청/응답 Pydantic 스키마. API 요청/응답 유효성 검사를 담당한다."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostBase(BaseModel):
    """게시글 공통 필드."""

    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)
    author: str = Field(min_length=1, max_length=50)


class PostCreate(PostBase):
    """게시글 작성 요청. 비밀번호가 필수다."""

    password: str = Field(min_length=1)


class PostUpdate(BaseModel):
    """게시글 수정 요청. 비밀번호가 일치해야 수정할 수 있다."""

    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)
    author: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1)


class PostDelete(BaseModel):
    """게시글 삭제 요청. 비밀번호가 일치해야 삭제할 수 있다."""

    password: str = Field(min_length=1)


class PostResponse(PostBase):
    """게시글 응답. 비밀번호(해시)는 포함하지 않는다."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    view_count: int
    created_at: datetime
    updated_at: datetime


class PostListResponse(BaseModel):
    """게시글 목록 응답. 10개 단위 페이지네이션 정보를 포함한다."""

    items: list[PostResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
