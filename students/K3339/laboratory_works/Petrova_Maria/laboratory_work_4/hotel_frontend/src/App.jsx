import { lazy, Suspense, useState } from 'react'
import { NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import { Alert, AppBar, Box, Button, Container, CircularProgress, Toolbar, Typography } from '@mui/material'
import Hello from './components/Hello.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
const HomePage = lazy(() => import('./pages/HomePage.jsx'))
const RoomsPage = lazy(() => import('./pages/RoomsPage.jsx'))
const AccommodationsPage = lazy(() => import('./pages/AccommodationsPage.jsx'))
const GuestsPage = lazy(() => import('./pages/GuestsPage.jsx'))
const EmployeesPage = lazy(() => import('./pages/EmployeesPage.jsx'))
const ReportsPage = lazy(() => import('./pages/ReportsPage.jsx'))
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import { useAuth } from './auth/useAuth.js'
import { getErrorMessage } from './services/api.js'

export default function App() {
  const { user, loading, logout } = useAuth()
  const navigate = useNavigate()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function handleLogout() {
    setBusy(true)
    setError('')
    try { await logout(); navigate('/login') }
    catch (error) { setError(`Серверный выход не подтверждён. ${getErrorMessage(error)}`) }
    finally { setBusy(false) }
  }
  const links = user ? [['/', 'Главная'], ...(user.is_staff === true ? [['/rooms', 'Номера'], ['/guests', 'Гости'], ['/accommodations', 'Заселения'], ['/employees', 'Сотрудники'], ['/reports', 'Отчёты']] : []), ['/profile', 'Профиль']]
    : [['/', 'Главная'], ...(!loading ? [['/login', 'Вход'], ['/register', 'Регистрация']] : [])]
  return (
    <>
      <AppBar position="static" color="inherit" elevation={0} sx={{ borderBottom: '1px solid', borderColor: 'divider' }}>
        <Container maxWidth="lg">
          <Toolbar disableGutters sx={{ gap: { xs: 1.5, lg: 3 }, flexWrap: 'wrap', py: 2 }}>
            <Typography variant="h6" component="div" sx={{ flexShrink: 0 }}>Управление гостиницей</Typography>
            <Box component="nav" aria-label="Основная навигация" sx={{ display: 'flex', flexWrap: 'wrap', gap: .5, order: { xs: 3, lg: 0 }, width: { xs: '100%', lg: 'auto' } }}>
              {links.map(([path, label]) => <Button key={path} component={NavLink} to={path} end={path === '/'} sx={{ '&.active': { bgcolor: 'action.selected', color: 'text.primary' } }}>{label}</Button>)}
            </Box>
            {user && <Box sx={{ ml: 'auto', display: 'flex', alignItems: 'center', gap: 2, minWidth: 0, maxWidth: '100%' }}>
              <Typography variant="body2" sx={{ overflowWrap: 'anywhere', minWidth: 0 }}>{user.first_name || user.username}</Typography>
              <Button onClick={handleLogout} disabled={busy}>{busy ? 'Выход…' : 'Выйти'}</Button>
            </Box>}
          </Toolbar>
          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
        </Container>
      </AppBar>
      <Container component="main" maxWidth="lg" sx={{ py: { xs: 3, md: 5 }, flex: 1, width: '100%' }}>
        <Suspense fallback={<CircularProgress aria-label="Загрузка страницы" />}><Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/hello" element={<Hello />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/profile" element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />
          <Route path="/rooms" element={<ProtectedRoute adminOnly><RoomsPage /></ProtectedRoute>} />
          <Route path="/accommodations" element={<ProtectedRoute adminOnly><AccommodationsPage /></ProtectedRoute>} />
          <Route path="/guests" element={<ProtectedRoute adminOnly><GuestsPage /></ProtectedRoute>} />
          <Route path="/employees" element={<ProtectedRoute adminOnly><EmployeesPage /></ProtectedRoute>} />
          <Route path="/reports" element={<ProtectedRoute adminOnly><ReportsPage /></ProtectedRoute>} />
          <Route path="*" element={<Typography variant="h4" component="h1">Страница не найдена</Typography>} />
        </Routes></Suspense>
      </Container>
      <Container component="footer" maxWidth="lg" sx={{ borderTop: '1px solid', borderColor: 'divider', py: 3 }}><Typography variant="body2" color="text.secondary">Гостиничный сервис · Система управления</Typography></Container>
    </>
  )
}
