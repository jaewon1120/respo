# Frontend

React 19 + TypeScript + Vite + Tailwind CSS + React Router 기반 게시판 UI. 전체 프로젝트 개요는 [루트 README](../README.md), 규칙은 [CLAUDE.md](../CLAUDE.md) 참고.

## 환경 격리

- `npm install`로 `node_modules/`에 격리 (`npm install -g` 사용 안 함)
- 모든 명령은 `npm run`을 거쳐 실행, `Frontend/`에서 실행

## 개발

```bash
npm install
npm run dev   # Vite dev 서버, 5173 포트
```

브라우저에서 Vite(5173)에 직접 접속하지 않고, 루트의 `nginx/dev.conf`를 통해 8080으로 접속합니다.

## 빌드

```bash
npm run build   # -> dist/ 생성, 직접 수정하지 않는다 (npm run build로만 재생성)
```

운영 환경에서는 `nginx/prod.conf`가 `dist/`를 정적으로 서빙합니다.

## 디렉터리 구조

```
src/
├── main.tsx / App.tsx        # 진입점, 라우팅
├── api/
│   ├── client.ts              # axios 인스턴스 (baseURL: /api), 에러 메시지 추출
│   └── posts.ts                # 게시글 API 호출 함수
├── types/post.ts              # Backend 스키마와 대응하는 타입
├── components/
│   ├── Header.tsx
│   ├── Pagination.tsx
│   ├── PostForm.tsx           # 작성/수정 공용 폼
│   └── SearchBar.tsx          # 제목/작성자/제목+작성자 검색
└── pages/
    ├── PostListPage.tsx        # 목록 + 검색 + 페이지네이션
    ├── PostDetailPage.tsx
    ├── PostWritePage.tsx
    └── PostEditPage.tsx
```

## API 통신 규칙

- 모든 API 호출은 `api/client.ts`의 `apiClient`(baseURL `/api`)를 통해서만 수행합니다.
- Vite/Uvicorn 포트를 프론트 코드에서 직접 참조하지 않습니다. Nginx가 `/api`를 백엔드로 프록시합니다.
