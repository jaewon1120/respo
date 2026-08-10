import { apiClient } from './client'
import type {
  Post,
  PostCreateInput,
  PostListResponse,
  PostUpdateInput,
  SearchType,
} from '../types/post'

export interface FetchPostsParams {
  page: number
  keyword?: string
  searchType?: SearchType
}

export async function fetchPosts({
  page,
  keyword,
  searchType,
}: FetchPostsParams): Promise<PostListResponse> {
  const response = await apiClient.get<PostListResponse>('/posts', {
    params: {
      page,
      keyword: keyword || undefined,
      search_type: searchType,
    },
  })
  return response.data
}

export async function fetchPost(id: string): Promise<Post> {
  const response = await apiClient.get<Post>(`/posts/${id}`)
  return response.data
}

export async function createPost(data: PostCreateInput): Promise<Post> {
  const response = await apiClient.post<Post>('/posts', data)
  return response.data
}

export async function updatePost(
  id: string,
  data: PostUpdateInput,
): Promise<Post> {
  const response = await apiClient.put<Post>(`/posts/${id}`, data)
  return response.data
}

export async function deletePost(id: string, password: string): Promise<void> {
  await apiClient.delete(`/posts/${id}`, { data: { password } })
}
