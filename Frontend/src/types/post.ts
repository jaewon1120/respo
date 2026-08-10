// 게시판 데이터 타입. Backend의 app/schemas/post.py와 필드를 동일하게 유지한다.

// Backend의 app/repository/post_repository.py SearchType과 동일하게 유지한다.
export type SearchType = 'title' | 'author' | 'both'

export interface Post {
  id: string
  title: string
  content: string
  author: string
  view_count: number
  created_at: string
  updated_at: string
}

export interface PostListResponse {
  items: Post[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface PostCreateInput {
  title: string
  content: string
  author: string
  password: string
}

export interface PostUpdateInput {
  title: string
  content: string
  author: string
  password: string
}
