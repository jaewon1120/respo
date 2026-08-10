import { useEffect, useState } from 'react'
import { createComment, deleteComment, fetchComments } from '../api/comments'
import { extractErrorMessage } from '../api/client'
import { CommentForm } from './CommentForm'
import { CommentItem } from './CommentItem'
import type { Comment, CommentCreateInput } from '../types/comment'

interface CommentSectionProps {
  postId: string
}

function countAll(comments: Comment[]): number {
  return comments.reduce((sum, comment) => sum + 1 + countAll(comment.replies), 0)
}

export function CommentSection({ postId }: CommentSectionProps) {
  const [comments, setComments] = useState<Comment[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    fetchComments(postId)
      .then((result) => {
        if (!cancelled) setComments(result)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [postId])

  async function reload() {
    setComments(await fetchComments(postId))
  }

  async function handleCreate(values: CommentCreateInput) {
    try {
      await createComment(postId, values)
    } catch (err) {
      throw new Error(extractErrorMessage(err, '댓글 등록에 실패했습니다.'))
    }
    await reload()
  }

  async function handleReply(parentId: string, values: CommentCreateInput) {
    try {
      await createComment(postId, { ...values, parent_id: parentId })
    } catch (err) {
      throw new Error(extractErrorMessage(err, '답글 등록에 실패했습니다.'))
    }
    await reload()
  }

  async function handleDelete(commentId: string) {
    const password = window.prompt('비밀번호를 입력하세요.')
    if (password === null) return

    try {
      await deleteComment(postId, commentId, password)
      await reload()
    } catch (err) {
      window.alert(extractErrorMessage(err, '삭제에 실패했습니다.'))
    }
  }

  return (
    <div className="mt-6 rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
      <h2 className="mb-4 text-lg font-bold text-gray-900">댓글 {countAll(comments)}개</h2>

      <CommentForm submitLabel="댓글 등록" onSubmit={handleCreate} />

      {loading ? (
        <p className="mt-4 text-sm text-gray-500">불러오는 중...</p>
      ) : comments.length === 0 ? (
        <p className="mt-4 text-sm text-gray-500">첫 댓글을 남겨보세요.</p>
      ) : (
        <ul className="mt-4 space-y-3">
          {comments.map((comment) => (
            <CommentItem
              key={comment.id}
              comment={comment}
              depth={0}
              onReply={handleReply}
              onDelete={handleDelete}
            />
          ))}
        </ul>
      )}
    </div>
  )
}
