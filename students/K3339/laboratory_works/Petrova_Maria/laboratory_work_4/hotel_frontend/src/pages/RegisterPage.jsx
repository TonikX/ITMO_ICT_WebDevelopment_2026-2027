import { Alert, Button, Card, CardContent, Stack, TextField, Typography } from '@mui/material'
import AuthStatus from '../components/AuthStatus.jsx'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import api, { getErrorMessage } from '../services/api.js'
import { useAuth } from '../auth/useAuth.js'

const emptyForm = { username: '', email: '', password: '', confirm: '' }

export default function RegisterPage() {
  const { user, loading, error: authError, checkAuth } = useAuth()
  const [form, setForm] = useState(emptyForm)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)
  function change(event) { setForm({ ...form, [event.target.name]: event.target.value }) }
  async function submit(event) {
    event.preventDefault()
    setError('')
    if (form.password !== form.confirm) { setError('Пароли не совпадают.'); return }
    setBusy(true)
    try {
      await api.post('/auth/users/', { username: form.username, email: form.email, password: form.password }, { publicRequest: true })
      setForm(emptyForm)
      setSuccess(true)
    } catch (error) { setError(getErrorMessage(error)) }
    finally { setBusy(false) }
  }
  if (loading || authError) return <AuthStatus loading={loading} error={authError} onRetry={checkAuth} />
  if (user) return <Card><CardContent><Typography component="h1" variant="h4" gutterBottom>Вы уже вошли</Typography><Button component={Link} to="/profile">Перейти в личный кабинет</Button></CardContent></Card>
  return <Card sx={{ maxWidth: 540, mx: 'auto' }}><CardContent>
    <Typography component="h1" variant="h4" sx={{ mb: 3 }}>Регистрация</Typography>
    {success ? <Alert severity="success">Аккаунт создан. <Link to="/login">Перейти ко входу</Link></Alert> : <Stack component="form" spacing={2} onSubmit={submit}>
      {[['username', 'Имя пользователя', 'text', 'username', 150], ['email', 'Email', 'email', 'email', 254], ['password', 'Пароль', 'password', 'new-password'], ['confirm', 'Подтверждение пароля', 'password', 'new-password']].map(([name, label, type, autoComplete, maxLength]) => <TextField key={name} label={label} name={name} type={type} autoComplete={autoComplete} value={form[name]} onChange={change} required disabled={busy} slotProps={{ htmlInput: { maxLength } }} />)}
      <Typography variant="body2" color="text.secondary">Используйте сложный пароль: не менее 8 символов, не только цифры.</Typography>
      <Button type="submit" variant="contained" disabled={busy}>{busy ? 'Создание…' : 'Зарегистрироваться'}</Button>
    </Stack>}
    {error && <Alert severity="error" sx={{ mt: 2 }}>{error}</Alert>}
  </CardContent></Card>
}
