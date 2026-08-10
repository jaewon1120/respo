import { useState, type FormEvent } from 'react'
import type { SearchType } from '../types/post'

interface SearchBarProps {
  initialKeyword: string
  initialSearchType: SearchType
  onSearch: (keyword: string, searchType: SearchType) => void
}

export function SearchBar({ initialKeyword, initialSearchType, onSearch }: SearchBarProps) {
  const [keyword, setKeyword] = useState(initialKeyword)
  const [searchType, setSearchType] = useState<SearchType>(initialSearchType)

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    onSearch(keyword.trim(), searchType)
  }

  return (
    <form onSubmit={handleSubmit} className="mb-4 flex gap-2">
      <select
        value={searchType}
        onChange={(e) => setSearchType(e.target.value as SearchType)}
        className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
      >
        <option value="title">제목</option>
        <option value="author">작성자</option>
        <option value="both">제목+작성자</option>
      </select>
      <input
        type="text"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="검색어를 입력하세요"
        className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
      />
      <button
        type="submit"
        className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-700"
      >
        검색
      </button>
    </form>
  )
}
