"""댓글 API 엔드포인트."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.comment import CommentCreate, CommentDelete, CommentResponse
from app.services import comment_service

router = APIRouter(prefix="/api/posts/{post_id}/comments", tags=["comments"])


@router.get("", response_model=list[CommentResponse])
def get_comments(post_id: str, db: Session = Depends(get_db)) -> list[CommentResponse]:
    """게시글의 댓글을 대댓글까지 트리 구조로 조회한다."""
    return comment_service.list_comments(db, post_id)


@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    post_id: str, data: CommentCreate, db: Session = Depends(get_db)
) -> CommentResponse:
    """댓글(또는 parent_id가 있으면 대댓글)을 작성한다 (닉네임/비밀번호 필수)."""
    try:
        comment = comment_service.create_comment(db, post_id, data)
    except comment_service.PostNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="게시글을 찾을 수 없습니다."
        ) from exc
    except comment_service.CommentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="원 댓글을 찾을 수 없습니다."
        ) from exc
    return CommentResponse.model_validate(comment)


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    post_id: str, comment_id: str, data: CommentDelete, db: Session = Depends(get_db)
) -> None:
    """비밀번호가 일치하면 댓글을 삭제한다 (대댓글이 있으면 함께 삭제)."""
    try:
        comment_service.delete_comment(db, comment_id, data.password)
    except comment_service.CommentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="댓글을 찾을 수 없습니다."
        ) from exc
    except comment_service.PasswordMismatchError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="비밀번호가 일치하지 않습니다."
        ) from exc
