import { Navigate } from 'react-router-dom'
import { useAuth } from '../auth/useAuth.js'
import AuthStatus from './AuthStatus.jsx'

export default function ProtectedRoute({ children, adminOnly = false }) {
  const { user, loading, error, checkAuth } = useAuth()
  if (loading || error) return <AuthStatus loading={loading} error={error} onRetry={checkAuth} />
  if (!user) return <Navigate to="/login" replace />
  if (adminOnly && user.is_staff !== true) return <Navigate to="/" replace />
  return children
}
