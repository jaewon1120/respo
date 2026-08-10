import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { fetchPosts } from '../api/posts'
import type { PostListResponse, SearchType } from '../types/post'
import { Pagination } from '../components/Pagination'
import { SearchBar } from '../components/SearchBar'

function buildListSearchParams(
  page: number,
  keyword: string,
  searchType: SearchType,
): Record<string, string> {
  const params: Record<string, string> = { page: String(page) }
  if (keyword) {
    params.keyword = keyword
    params.search_type = searchType
  }
  return params
}

function formatDate(value: string): string {
  return new Date(value).toLocaleString('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function PostListPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const page = Number(searchParams.get('page') ?? '1')
  const keyword = searchParams.get('keyword') ?? ''
  const searchType = (searchParams.get('search_type') as SearchType | null) ?? 'title'
  const [data, setData] = useState<PostListResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError(null)
    fetchPosts({ page, keyword: keyword || undefined, searchType })
      .then((result) => {
        if (!cancelled) setData(result)
      })
      .catch(() => {
        if (!cancelled) setError('게시글 목록을 불러오지 못했습니다.')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [page, keyword, searchType])

  function handlePageChange(nextPage: number) {
    setSearchParams(buildListSearchParams(nextPage, keyword, searchType))
  }

  function handleSearch(nextKeyword: string, nextSearchType: SearchType) {
    setSearchParams(buildListSearchParams(1, nextKeyword, nextSearchType))
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">게시글 목록</h1>

      <SearchBar initialKeyword={keyword} initialSearchType={searchType} onSearch={handleSearch} />

      {loading && <p className="py-12 text-center text-gray-500">불러오는 중...</p>}
      {error && <p className="py-12 text-center text-red-600">{error}</p>}

      {!loading && !error && data && (
        <>
          <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-gray-200 bg-gray-50 text-gray-500">
                <tr>
                  <th className="px-4 py-3 font-medium">제목</th>
                  <th className="w-32 px-4 py-3 font-medium">작성자</th>
                  <th className="w-40 px-4 py-3 font-medium">작성일</th>
                  <th className="w-20 px-4 py-3 font-medium">조회수</th>
                </tr>
              </thead>
              <tbody>
                {data.items.length === 0 && (
                  <tr>
                    <td colSpan={4} className="px-4 py-12 text-center text-gray-400">
                      {keyword ? '검색 결과가 없습니다.' : '등록된 게시글이 없습니다.'}
                    </td>
                  </tr>
                )}
                {data.items.map((post) => (
                  <tr
                    key={post.id}
                    className="cursor-pointer border-b border-gray-100 last:border-0 hover:bg-gray-50"
                    onClick={() => navigate(`/posts/${post.id}`)}
                  >
                    <td className="px-4 py-3 font-medium text-gray-900">{post.title}</td>
                    <td className="px-4 py-3 text-gray-600">{post.author}</td>
                    <td className="px-4 py-3 text-gray-500">{formatDate(post.created_at)}</td>
                    <td className="px-4 py-3 text-gray-500">{post.view_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <Pagination page={data.page} totalPages={data.total_pages} onPageChange={handlePageChange} />
        </>
      )}
    </div>
  )
}
