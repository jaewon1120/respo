import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { deletePost, fetchPost } from '../api/posts'
import { extractErrorMessage } from '../api/client'
import { CommentSection } from '../components/CommentSection'
import type { Post } from '../types/post'

function formatDate(value: string): string {
  return new Date(value).toLocaleString('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function PostDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [post, setPost] = useState<Post | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    let cancelled = false
    fetchPost(id)
      .then((result) => {
        if (!cancelled) setPost(result)
      })
      .catch(() => {
        if (!cancelled) setError('게시글을 찾을 수 없습니다.')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [id])

  async function handleDelete() {
    if (!id) return
    const password = window.prompt('비밀번호를 입력하세요.')
    if (password === null) return

    try {
      await deletePost(id, password)
      navigate('/')
    } catch (err) {
      window.alert(extractErrorMessage(err, '삭제에 실패했습니다.'))
    }
  }

  if (loading) return <p className="py-12 text-center text-gray-500">불러오는 중...</p>
  if (error || !post) return <p className="py-12 text-center text-red-600">{error}</p>

  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <div className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
        <h1 className="mb-3 text-2xl font-bold text-gray-900">{post.title}</h1>
        <div className="mb-6 flex flex-wrap gap-x-4 gap-y-1 border-b border-gray-100 pb-4 text-sm text-gray-500">
          <span>작성자: {post.author}</span>
          <span>작성일: {formatDate(post.created_at)}</span>
          <span>수정일: {formatDate(post.updated_at)}</span>
          <span>조회수: {post.view_count}</span>
        </div>
        <p className="whitespace-pre-wrap text-gray-800">{post.content}</p>
      </div>

      <div className="mt-6 flex justify-between">
        <Link
          to="/"
          className="rounded-md border border-gray-300 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
        >
          목록으로
        </Link>
        <div className="flex gap-2">
          <Link
            to={`/posts/${post.id}/edit`}
            className="rounded-md border border-gray-300 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
          >
            수정
          </Link>
          <button
            type="button"
            onClick={handleDelete}
            className="rounded-md bg-red-600 px-4 py-2 text-sm text-white hover:bg-red-700"
          >
            삭제
          </button>
        </div>
      </div>

      <CommentSection postId={post.id} />
    </div>
  )
}
