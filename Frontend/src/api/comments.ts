import { apiClient } from './client'
import type { Comment, CommentCreateInput } from '../types/comment'

export async function fetchComments(postId: string): Promise<Comment[]> {
  const response = await apiClient.get<Comment[]>(`/posts/${postId}/comments`)
  return response.data
}

export async function createComment(
  postId: string,
  data: CommentCreateInput,
): Promise<Comment> {
  const response = await apiClient.post<Comment>(`/posts/${postId}/comments`, data)
  return response.data
}

export async function deleteComment(
  postId: string,
  commentId: string,
  password: string,
): Promise<void> {
  await apiClient.delete(`/posts/${postId}/comments/${commentId}`, {
    data: { password },
  })
}
