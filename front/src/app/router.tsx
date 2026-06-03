import { Navigate, Outlet, Route, Routes } from 'react-router-dom'
import { LoginPage } from '../features/auth/LoginPage'
import { TopicListPage } from '../features/topics/TopicListPage'
import { TopicDetailPage } from '../features/topics/TopicDetailPage'
import { TermSearchPage } from '../features/terms/TermSearchPage'
import { AdminTopicForm } from '../features/admin/AdminTopicForm'
import { AdminSchemeUpload } from '../features/admin/AdminSchemeUpload'
import { AdminAttachmentUpload } from '../features/admin/AdminAttachmentUpload'
import { AdminTermsPage } from '../features/admin/AdminTermsPage'
import { AdminPendingTopicsPage } from '../features/admin/AdminPendingTopicsPage'
import { AdminUsersPage } from '../features/admin/AdminUsersPage'
import { AdminPresentationUpload } from '../features/admin/AdminPresentationUpload'
import { NotFoundPage } from '../pages/NotFoundPage'
import { Layout } from './Layout'
import { useAuth } from '../shared/hooks/useAuth'

const ProtectedRoute = ({ adminOnly = false, teacherOrAdmin = false }) => {
  const { isAuthenticated, isAdmin, isTeacherOrAdmin, isLoading } = useAuth()
  if (isLoading) return null
  if (!isAuthenticated) return <Navigate to="/login" replace />
  if (adminOnly && !isAdmin) return <Navigate to="/" replace />
  if (teacherOrAdmin && !isTeacherOrAdmin) return <Navigate to="/" replace />
  return <Outlet />
}

export const AppRouter = () => (
  <Routes>
    <Route path="/login" element={<LoginPage />} />

    <Route element={<Layout />}>
      <Route path="/" element={<TopicListPage />} />
      <Route path="/topics/:id" element={<TopicDetailPage />} />
      <Route path="/terms" element={<TermSearchPage />} />

      {/* Teacher + Admin */}
      <Route element={<ProtectedRoute teacherOrAdmin />}>
        <Route path="/topics/new" element={<AdminTopicForm />} />
        <Route path="/admin/topics/:id/schemes" element={<AdminSchemeUpload />} />
        <Route path="/admin/topics/:id/attachments" element={<AdminAttachmentUpload />} />
        <Route path="/admin/topics/:id/presentations" element={<AdminPresentationUpload />} />
      </Route>

      {/* Admin only */}
      <Route element={<ProtectedRoute adminOnly />}>
        <Route path="/admin/topics/new" element={<AdminTopicForm />} />
        <Route path="/admin/topics/:id/edit" element={<AdminTopicForm />} />
        <Route path="/admin/terms" element={<AdminTermsPage />} />
        <Route path="/admin/pending" element={<AdminPendingTopicsPage />} />
        <Route path="/admin/users" element={<AdminUsersPage />} />
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Route>
  </Routes>
)
