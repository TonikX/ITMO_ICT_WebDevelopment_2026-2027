import { Alert, Button, Card, CardContent, Stack, TextField, Typography } from '@mui/material'
import AuthStatus from '../components/AuthStatus.jsx'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/useAuth.js'
import { getErrorMessage } from '../services/api.js'

export default function LoginPage() {
  const { user, login, loading, error: authError, checkAuth } = useAuth()
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      await login(username, password)
      setPassword('')
      navigate('/')
    } catch (error) {
      setError(getErrorMessage(error))
      setPassword('')
    } finally { setBusy(false) }
  }

  if (loading || authError) return <AuthStatus loading={loading} error={authError} onRetry={checkAuth} />
  if (user) return <Card><CardContent><Typography component="h1" variant="h4" gutterBottom>Вы уже вошли</Typography><Button component={Link} to="/profile">Перейти в личный кабинет</Button></CardContent></Card>
  return <Card sx={{ maxWidth: 540, mx: 'auto' }}><CardContent>
    <Typography component="h1" variant="h4" sx={{ mb: 3 }}>Вход</Typography>
    <Stack component="form" spacing={2} onSubmit={handleSubmit}>
      <TextField label="Имя пользователя" name="username" autoComplete="username" value={username} onChange={e => setUsername(e.target.value)} required disabled={busy} slotProps={{ htmlInput: { maxLength: 150 } }} />
      <TextField label="Пароль" name="password" type="password" autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} required disabled={busy} />
      <Button type="submit" variant="contained" disabled={busy}>{busy ? 'Вход…' : 'Войти'}</Button>
      {error && <Alert severity="error">{error}</Alert>}
    </Stack>
    <Typography sx={{ mt: 3 }}>Нет аккаунта? <Link to="/register">Зарегистрироваться</Link></Typography>
  </CardContent></Card>
}
