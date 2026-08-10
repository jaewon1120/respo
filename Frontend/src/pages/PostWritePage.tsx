import { useNavigate } from 'react-router-dom'
import { createPost } from '../api/posts'
import { extractErrorMessage } from '../api/client'
import { PostForm, type PostFormValues } from '../components/PostForm'

export function PostWritePage() {
  const navigate = useNavigate()

  async function handleSubmit(values: PostFormValues) {
    try {
      const post = await createPost(values)
      navigate(`/posts/${post.id}`)
    } catch (err) {
      throw new Error(extractErrorMessage(err, '게시글 작성에 실패했습니다.'))
    }
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">글쓰기</h1>
      <PostForm
        submitLabel="등록"
        passwordHelperText="수정/삭제 시 필요하니 잊지 마세요."
        onSubmit={handleSubmit}
      />
    </div>
  )
}
