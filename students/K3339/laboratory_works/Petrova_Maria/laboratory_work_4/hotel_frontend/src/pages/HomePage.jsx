import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Alert, Box, Button, Card, CardContent, Chip, CircularProgress, Divider, Stack, Typography } from '@mui/material'
import { useAuth } from '../auth/useAuth.js'
import api, { getErrorMessage } from '../services/api.js'
import AuthStatus from '../components/AuthStatus.jsx'

export default function HomePage() {
  const { user, loading: authLoading, error: authError, checkAuth } = useAuth()
  const [roomResult, setRoomResult] = useState(null)
  const [selectedRoomId, setSelectedRoomId] = useState(null)
  const [reload, setReload] = useState(0)
  const [result, setResult] = useState(null)
  const current = result?.userId === user?.id ? result : null
  const data = current?.data
  const error = current?.error
  const forbidden = current?.forbidden
  const loading = Boolean(user?.is_staff === true && !current)
  const roomCurrent = roomResult?.userId === user?.id ? roomResult : null
  const selectedRoom = roomCurrent?.rooms?.find(room => room.id === selectedRoomId) || null
  const floors = [...new Set((roomCurrent?.rooms || []).map(room => room.floor_number))].sort((a, b) => a - b)
  function retry() { setResult(null); setRoomResult(null); setReload(value => value + 1) }
  useEffect(() => {
    if (authLoading || user?.is_staff !== true) return
    const controller = new AbortController()
    api.get('/api/dashboard/', { signal: controller.signal })
      .then(response => setResult({ userId: user.id, data: response.data }))
      .catch(error => {
        if (controller.signal.aborted) return
        setResult({ userId: user.id, forbidden: error.response?.status === 403,
          error: error.response?.status === 403 ? '' : getErrorMessage(error) })
      })
    api.get('/api/rooms/', { signal: controller.signal })
      .then(response => { if (!controller.signal.aborted) {
        setRoomResult({ userId: user.id, rooms: response.data })
        setSelectedRoomId(id => response.data.some(room => room.id === id) ? id : null)
      } })
      .catch(error => { if (!controller.signal.aborted) setRoomResult({ userId: user.id, error: getErrorMessage(error) }) })
    return () => controller.abort()
  }, [user, authLoading, reload])

  const occupancy = data?.total_rooms > 0 ? Math.round(data.occupied_rooms / data.total_rooms * 100) : 0
  if (authLoading || authError) return <AuthStatus loading={authLoading} error={authError} onRetry={checkAuth} />
  if (!user) return <>
    <Typography component="h1" variant="h4" gutterBottom>Добро пожаловать!</Typography>
    <Card><CardContent><Typography sx={{ mb: 3 }}>Войдите в гостиничный сервис, чтобы открыть свой аккаунт.</Typography><Button component={Link} to="/login" variant="contained">Войти</Button><Button component={Link} to="/register" sx={{ ml: 1 }}>Регистрация</Button></CardContent></Card>
  </>
  if (user.is_staff !== true) return <>
    <Typography component="h1" variant="h4" gutterBottom>Добро пожаловать!</Typography>
    <Typography color="text.secondary" sx={{ mb: 3 }}>Вы вошли в гостиничный сервис</Typography>
    <Typography variant="h6" sx={{ mb: 3, overflowWrap: 'anywhere' }}>Здравствуйте, {user.first_name || user.username}!</Typography>
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: 'minmax(0, 1fr)', md: '1fr 1fr' }, gap: 3 }}>
      <Card><CardContent>
        <Typography component="h2" variant="h6" gutterBottom>Мой аккаунт</Typography>
        <Typography sx={{ overflowWrap: 'anywhere', mb: 1 }}>Имя пользователя: <strong>{user.username}</strong></Typography>
        <Typography sx={{ overflowWrap: 'anywhere', mb: 3 }}>Email: {user.email || 'Не указан'}</Typography>
        <Button component={Link} to="/profile" variant="contained">Перейти в профиль</Button>
      </CardContent></Card>
      <Card><CardContent>
        <Typography component="h2" variant="h6" gutterBottom>Возможности аккаунта</Typography>
        <Typography color="text.secondary" sx={{ mb: 3 }}>В личном кабинете вы можете просматривать и изменять свои учётные данные, а также обновлять пароль</Typography>
        <Button component={Link} to="/profile" variant="outlined">Изменить данные</Button>
      </CardContent></Card>
    </Box>
  </>
  return <>
    <Box sx={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'baseline', gap: 1, mb: 3 }}>
      <Box><Typography component="h1" variant="h4" gutterBottom>Номерной фонд гостиницы</Typography><Typography color="text.secondary">Управление номерами и текущей занятостью</Typography></Box>
      {data && <Typography variant="body2" color="text.secondary">{new Date(`${data.date}T12:00:00`).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })}</Typography>}
    </Box>
    {loading && <Stack direction="row" sx={{ gap: 2, alignItems: 'center', mb: 3 }} role="status"><CircularProgress size={24} /><Typography>Загрузка информации…</Typography></Stack>}
    {forbidden && <Alert severity="error" sx={{ mb: 3 }}>Доступ к данным гостиницы ограничен.</Alert>}
    {error && <Alert severity="error" sx={{ mb: 3 }}>{error}</Alert>}
    {data && <Stack direction="row" divider={<Divider orientation="vertical" flexItem />} sx={{ flexWrap: 'wrap', columnGap: 2, rowGap: 1, mb: 3 }} aria-label="Статистика гостиницы">
      {[[data.total_rooms, 'Всего номеров'], [data.available_rooms, 'Свободно'], [data.occupied_rooms, 'Занято'], [data.current_guests, 'Проживающих гостей'], [`${occupancy}%`, 'Занятость']].map(([value, label]) => <Typography key={label} variant="body2" color="text.secondary"><Box component="strong" sx={{ color: 'text.primary', fontSize: '1rem', mr: .5 }}>{value}</Box>{label}</Typography>)}
    </Stack>}
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: 'minmax(0, 1fr)', md: 'minmax(0, 2fr) minmax(0, 1fr)' }, gap: 3, alignItems: 'start', mb: 3 }}>
    <Card><CardContent>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', gap: 2, mb: 3 }}>
        <Typography component="h2" variant="h6">Номера по этажам</Typography>
        <Stack direction="row" spacing={2} aria-label="Обозначения статусов номеров">
          {[[false, 'Свободен'], [true, 'Занят']].map(([occupied, label]) => <Box key={label} sx={{ display: 'flex', alignItems: 'center', gap: 1 }}><Box sx={{ width: 12, height: 12, border: '1px solid', borderColor: occupied ? 'error.main' : 'success.main', bgcolor: occupied ? '#FFF1F1' : '#EDF6F0', borderRadius: .5 }} /><Typography variant="body2">{occupied ? 'Занято' : 'Свободно'}{roomCurrent?.rooms && ` — ${roomCurrent.rooms.filter(room => room.is_occupied === occupied).length}`}</Typography></Box>)}
        </Stack>
      </Box>
      {!roomCurrent && <CircularProgress size={26} aria-label="Загрузка номерного фонда" />}
      {roomCurrent?.error && <Alert severity="error">Не удалось загрузить номерной фонд. {roomCurrent.error}</Alert>}
      {roomCurrent?.rooms?.length === 0 && <Alert severity="info">Номеров пока нет.</Alert>}
      {floors.map(floor => <Box key={floor} sx={{ display: 'flex', flexDirection: { xs: 'column', sm: 'row' }, alignItems: { sm: 'center' }, gap: 2, py: 2, borderTop: '1px solid', borderColor: 'divider' }}>
        <Typography sx={{ width: 90, flexShrink: 0, fontWeight: 600 }}>{floor} этаж</Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, minWidth: 0 }}>
          {roomCurrent.rooms.filter(room => room.floor_number === floor).sort((a, b) => a.number.localeCompare(b.number, 'ru', { numeric: true })).map(room => <Button key={room.id} onClick={() => setSelectedRoomId(room.id)} aria-pressed={selectedRoom?.id === room.id} aria-label={`Номер ${room.number}: ${room.is_occupied ? 'Занят' : 'Свободен'}`} variant="outlined" sx={{ minWidth: 70, maxWidth: '100%', minHeight: 48, outline: selectedRoom?.id === room.id ? '2px solid currentColor' : undefined, outlineOffset: 2, fontWeight: selectedRoom?.id === room.id ? 750 : 600, overflowWrap: 'anywhere', color: room.is_occupied ? 'error.main' : 'success.main', borderColor: room.is_occupied ? 'error.main' : 'success.main', bgcolor: room.is_occupied ? '#FFF1F1' : '#EDF6F0', '&:hover': { bgcolor: room.is_occupied ? '#FBE5E5' : '#DFEEE4', borderColor: 'currentColor' } }}>{room.number}</Button>)}
        </Box>
      </Box>)}
    </CardContent></Card>
      <Card component="section" aria-labelledby="room-info-title"><CardContent>
        <Typography id="room-info-title" component="h2" variant="h6" sx={{ mb: 3 }}>Информация о номере</Typography>
        {!selectedRoom ? <Typography color="text.secondary">Выберите номер на схеме, чтобы посмотреть информацию</Typography> : <>
          <Typography component="h3" variant="h6" sx={{ mb: 2 }}>Номер {selectedRoom.number}</Typography>
          <Box component="dl" sx={{ m: 0, display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: .5 }}>
            {[['Этаж', selectedRoom.floor_number], ['Тип номера', selectedRoom.room_type_name], ['Вместимость', `${selectedRoom.capacity} чел.`], ['Стоимость за ночь', Number(selectedRoom.price_per_night).toLocaleString('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 2 })]].map(([label, value]) => <Box key={label} sx={{ mb: 1.5 }}><Typography component="dt" variant="body2" color="text.secondary">{label}</Typography><Typography component="dd" sx={{ m: 0, overflowWrap: 'anywhere' }}>{value}</Typography></Box>)}
          </Box>
          <Chip size="small" label={selectedRoom.is_occupied ? 'Занят' : 'Свободен'} color={selectedRoom.is_occupied ? 'error' : 'success'} variant="outlined" />
        </>}
        <Stack spacing={1} sx={{ mt: 3, alignItems: 'start' }}>
          <Button component={Link} to="/rooms" variant="outlined">Все номера</Button>
          {selectedRoom && !selectedRoom.is_occupied && <Button component={Link} to="/accommodations" state={{ roomId: selectedRoom.id }} variant="contained">Заселить</Button>}
        </Stack>
      </CardContent></Card>
    </Box>
    {(error || forbidden || roomCurrent?.error) && <Button onClick={retry} sx={{ mb: 3 }}>Повторить загрузку</Button>}
    <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 3 }}>
      <Button component={Link} to="/accommodations" variant="contained">Заселить гостя</Button>
      <Button component={Link} to="/guests#add-guest" variant="outlined">Добавить гостя</Button>
    </Stack>
    {data && <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 3, pt: 2, borderTop: '1px solid', borderColor: 'divider' }}>{[['Этажей', data.floors], ['Типов номеров', data.room_types], ['Действующих сотрудников', data.active_employees]].map(([label, value]) => <Typography key={label} variant="body2" color="text.secondary">{label}: <strong>{value}</strong></Typography>)}</Box>}
  </>
}
