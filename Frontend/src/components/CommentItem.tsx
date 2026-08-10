import { useState } from 'react'
import { CommentForm } from './CommentForm'
import type { Comment, CommentCreateInput } from '../types/comment'

function formatDate(value: string): string {
  return new Date(value).toLocaleString('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

interface CommentItemProps {
  comment: Comment
  depth: number
  onReply: (parentId: string, values: CommentCreateInput) => Promise<void>
  onDelete: (commentId: string) => void
}

export function CommentItem({ comment, depth, onReply, onDelete }: CommentItemProps) {
  const [replying, setReplying] = useState(false)

  return (
    <li
      className="border-t border-gray-100 pt-3 first:border-t-0 first:pt-0"
      style={{ marginLeft: depth > 0 ? 20 : 0 }}
    >
      <div className="flex items-baseline justify-between">
        <span className="text-sm font-medium text-gray-900">{comment.nickname}</span>
        <span className="text-xs text-gray-400">{formatDate(comment.created_at)}</span>
      </div>
      <p className="mt-1 whitespace-pre-wrap text-sm text-gray-800">{comment.content}</p>
      <div className="mt-1 flex gap-3 text-xs text-gray-500">
        <button
          type="button"
          onClick={() => setReplying((value) => !value)}
          className="hover:text-blue-600"
        >
          답글
        </button>
        <button type="button" onClick={() => onDelete(comment.id)} className="hover:text-red-600">
          삭제
        </button>
      </div>

      {replying && (
        <div className="mt-2">
          <CommentForm
            parentId={comment.id}
            submitLabel="답글 등록"
            onCancel={() => setReplying(false)}
            onSubmit={(values) => onReply(comment.id, values)}
          />
        </div>
      )}

      {comment.replies.length > 0 && (
        <ul className="mt-3 space-y-3">
          {comment.replies.map((reply) => (
            <CommentItem
              key={reply.id}
              comment={reply}
              depth={depth + 1}
              onReply={onReply}
              onDelete={onDelete}
            />
          ))}
        </ul>
      )}
    </li>
  )
}
