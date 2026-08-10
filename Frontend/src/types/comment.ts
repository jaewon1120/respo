// 댓글 데이터 타입. Backend의 app/schemas/comment.py와 필드를 동일하게 유지한다.

export interface Comment {
  id: string
  post_id: string
  parent_id: string | null
  nickname: string
  content: string
  created_at: string
  replies: Comment[]
}

export interface CommentCreateInput {
  nickname: string
  content: string
  password: string
  parent_id?: string | null
}
