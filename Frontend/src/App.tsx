import { Route, Routes } from 'react-router-dom'
import { Header } from './components/Header'
import { PostListPage } from './pages/PostListPage'
import { PostDetailPage } from './pages/PostDetailPage'
import { PostWritePage } from './pages/PostWritePage'
import { PostEditPage } from './pages/PostEditPage'

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <Routes>
        <Route path="/" element={<PostListPage />} />
        <Route path="/write" element={<PostWritePage />} />
        <Route path="/posts/:id" element={<PostDetailPage />} />
        <Route path="/posts/:id/edit" element={<PostEditPage />} />
      </Routes>
    </div>
  )
}

export default App
