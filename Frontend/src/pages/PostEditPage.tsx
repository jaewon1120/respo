import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { fetchPost, updatePost } from '../api/posts'
import { extractErrorMessage } from '../api/client'
import { PostForm, type PostFormValues } from '../components/PostForm'
import type { Post } from '../types/post'

export function PostEditPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [post, setPost] = useState<Post | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    fetchPost(id)
      .then(setPost)
      .catch(() => setError('게시글을 찾을 수 없습니다.'))
      .finally(() => setLoading(false))
  }, [id])

  async function handleSubmit(values: PostFormValues) {
    if (!id) return
    try {
      await updatePost(id, values)
      navigate(`/posts/${id}`)
    } catch (err) {
      throw new Error(extractErrorMessage(err, '게시글 수정에 실패했습니다.'))
    }
  }

  if (loading) return <p className="py-12 text-center text-gray-500">불러오는 중...</p>
  if (error || !post) return <p className="py-12 text-center text-red-600">{error}</p>

  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">글 수정</h1>
      <PostForm
        initialValues={{ title: post.title, content: post.content, author: post.author }}
        submitLabel="수정 완료"
        passwordHelperText="작성 시 입력한 비밀번호를 입력하세요."
        onSubmit={handleSubmit}
      />
    </div>
  )
}
