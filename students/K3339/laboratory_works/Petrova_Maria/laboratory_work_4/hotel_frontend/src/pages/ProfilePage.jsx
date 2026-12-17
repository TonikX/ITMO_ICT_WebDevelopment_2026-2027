import { useState } from 'react'
import { Alert, Box, Button, Card, CardContent, Divider, Stack, TextField, Typography } from '@mui/material'
import { useAuth } from '../auth/useAuth.js'
import api, { getErrorMessage } from '../services/api.js'

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [email, setEmail] = useState(user.email || '')
  const [username, setUsername] = useState(user.username)
  const [usernamePassword, setUsernamePassword] = useState('')
  const [passwords, setPasswords] = useState({ current: '', next: '', confirm: '' })
  const [busy, setBusy] = useState('')
  const [messages, setMessages] = useState({})

  async function save(kind, path, data, method = 'post') {
    setBusy(kind)
    setMessages(previous => ({ ...previous, [kind]: {} }))
    try {
      await api[method](path, data)
      if (kind === 'password') setPasswords({ current: '', next: '', confirm: '' })
      if (kind === 'username') setUsernamePassword('')
      setMessages(previous => ({ ...previous, [kind]: { success: 'Изменения сохранены.' } }))
      try { await refreshUser() }
      catch { setMessages(previous => ({ ...previous, [kind]: { success: 'Изменения сохранены.', error: 'Не удалось обновить профиль. Обновите страницу, чтобы повторить проверку.' } })) }
    } catch (error) { setMessages(previous => ({ ...previous, [kind]: { error: getErrorMessage(error) } })) }
    finally { setBusy('') }
  }
  function changePassword(event) {
    event.preventDefault()
    if (passwords.next !== passwords.confirm) {
      setMessages(previous => ({ ...previous, password: { error: 'Новые пароли не совпадают.' } }))
      return
    }
    save('password', '/auth/users/set_password/', { current_password: passwords.current, new_password: passwords.next })
  }
  function feedback(kind) {
    return <>{messages[kind]?.error && <Alert severity="error">{messages[kind].error}</Alert>}{messages[kind]?.success && <Alert severity="success">{messages[kind].success}</Alert>}</>
  }
  return <>
    <Typography component="h1" variant="h4" gutterBottom>Профиль</Typography>
    <Typography color="text.secondary" sx={{ mb: 3 }}>Данные аккаунта и настройки входа</Typography>
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: 'minmax(0, 1fr)', md: 'minmax(0, 1.15fr) minmax(0, 1fr)' }, gap: 3, alignItems: 'start' }}>
      <Card><CardContent>
        <Typography component="h2" variant="h6" gutterBottom>Личные данные</Typography>
        <Box sx={{ overflowWrap: 'anywhere', mb: 3 }}>
          <Typography>Имя пользователя: <strong>{user.username}</strong></Typography>
          <Typography>Email: {user.email || 'Не указан'}</Typography>
        </Box>
        <Divider sx={{ mb: 3 }} />
        <Typography component="h3" variant="subtitle1" fontWeight={600} sx={{ mb: 2 }}>Изменить email</Typography>
        <Stack component="form" spacing={2} onSubmit={e => { e.preventDefault(); save('email', '/auth/users/me/', { email }, 'patch') }}>
          <TextField label="Email" name="email" type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} required disabled={Boolean(busy)} slotProps={{ htmlInput: { maxLength: 254 } }} />
          <Button type="submit" variant="contained" disabled={Boolean(busy)} sx={{ alignSelf: 'start' }}>{busy === 'email' ? 'Сохранение…' : 'Сохранить email'}</Button>
          {feedback('email')}
        </Stack>
        <Divider sx={{ my: 3 }} />
        <Typography component="h3" variant="subtitle1" fontWeight={600} sx={{ mb: 2 }}>Изменить имя пользователя</Typography>
        <Stack component="form" spacing={2} onSubmit={e => { e.preventDefault(); save('username', '/auth/users/set_username/', { new_username: username, current_password: usernamePassword }) }}>
          <TextField label="Новое имя пользователя" name="new_username" autoComplete="username" value={username} onChange={e => setUsername(e.target.value)} required disabled={Boolean(busy)} slotProps={{ htmlInput: { maxLength: 150 } }} />
          <TextField label="Текущий пароль" name="username_password" type="password" autoComplete="current-password" value={usernamePassword} onChange={e => setUsernamePassword(e.target.value)} required disabled={Boolean(busy)} />
          <Button type="submit" variant="contained" disabled={Boolean(busy)} sx={{ alignSelf: 'start' }}>{busy === 'username' ? 'Сохранение…' : 'Сохранить имя пользователя'}</Button>
          {feedback('username')}
        </Stack>
      </CardContent></Card>
      <Card><CardContent>
        <Typography component="h2" variant="h6" sx={{ mb: 3 }}>Безопасность</Typography>
        <Stack component="form" spacing={2} onSubmit={changePassword}>
          {[['current', 'Текущий пароль', 'current-password'], ['next', 'Новый пароль', 'new-password'], ['confirm', 'Подтверждение нового пароля', 'new-password']].map(([key, label, autoComplete]) => <TextField key={key} label={label} name={{ current: 'current_password', next: 'new_password', confirm: 'confirm_password' }[key]} type="password" autoComplete={autoComplete} value={passwords[key]} onChange={e => setPasswords({ ...passwords, [key]: e.target.value })} required disabled={Boolean(busy)} />)}
          <Button type="submit" variant="contained" disabled={Boolean(busy)} sx={{ alignSelf: 'start' }}>{busy === 'password' ? 'Сохранение…' : 'Сохранить пароль'}</Button>
          {feedback('password')}
        </Stack>
      </CardContent></Card>
    </Box>
  </>
}
