import axios from 'axios'

// 브라우저는 항상 Nginx를 거치므로, Nginx가 /api를 백엔드(uvicorn)로 프록시한다.
// 프론트에서는 상대 경로만 사용하고 vite/uvicorn 포트를 직접 참조하지 않는다.
export const apiClient = axios.create({
  baseURL: '/api',
})

// FastAPI는 오류 응답을 {"detail": "메시지"} 형태로 내려준다.
export function extractErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string') {
      return detail
    }
  }
  return fallback
}
