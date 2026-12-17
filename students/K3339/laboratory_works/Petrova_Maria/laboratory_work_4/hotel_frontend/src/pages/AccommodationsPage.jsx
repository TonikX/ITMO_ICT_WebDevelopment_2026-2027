import { useEffect, useState } from 'react'
import { Alert, Box, Button, Card, CardContent, Chip, CircularProgress, Dialog, DialogActions, DialogContent, DialogTitle, Stack, Tab, Tabs, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, TextField, Typography } from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'
import { useLocation } from 'react-router-dom'
import CheckInForm from '../components/CheckInForm.jsx'

function formatDate(value) {
  return new Date(`${value}T12:00:00`).toLocaleDateString('ru-RU')
}

function localDate() {
  const now = new Date()
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
}

export default function AccommodationsPage() {
  const [today, setToday] = useState(localDate)
  useEffect(() => {
    let timer
    function scheduleMidnight() {
      const now = new Date()
      const midnight = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1)
      timer = setTimeout(() => { setToday(localDate()); scheduleMidnight() }, midnight - now)
    }
    function updateDate() { setToday(localDate()) }
    scheduleMidnight()
    window.addEventListener('focus', updateDate)
    return () => { clearTimeout(timer); window.removeEventListener('focus', updateDate) }
  }, [])
  const [tab, setTab] = useState('active')
  const [search, setSearch] = useState('')
  const [data, setData] = useState({ accommodations: [], stays: [], rooms: [], guests: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [reload, setReload] = useState(0)
  const { state } = useLocation()
  const [checkInOpen, setCheckInOpen] = useState(Boolean(state?.roomId))
  const [initialRoom, setInitialRoom] = useState(state?.roomId)
  const [selected, setSelected] = useState(null)
  const [departure, setDeparture] = useState('')
  const [saving, setSaving] = useState(false)
  const [checkoutError, setCheckoutError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    Promise.all(['/api/accommodations/', '/api/stays/', '/api/rooms/', '/api/guests/'].map(path => api.get(path, { signal: controller.signal })))
      .then(([accommodations, stays, rooms, guests]) => {
        if (!controller.signal.aborted) setData({ accommodations: accommodations.data, stays: stays.data, rooms: rooms.data, guests: guests.data })
      })
      .catch(error => { if (!controller.signal.aborted) setError(getErrorMessage(error)) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [reload])

  function refresh() {
    setLoading(true)
    setError('')
    setReload(value => value + 1)
  }
  function roomNumber(item) {
    return data.rooms.find(room => room.id === item.room)?.number || `ID ${item.room}`
  }
  function guestNames(item) {
    return data.stays.filter(stay => stay.accommodation === item.id).map(stay => {
      const guest = data.guests.find(guest => guest.id === stay.guest)
      return guest ? [guest.last_name, guest.first_name, guest.middle_name].filter(Boolean).join(' ') : `Гость ID ${stay.guest}`
    }).join(', ') || 'Гости не указаны'
  }
  function openCheckout(item) {
    setSelected(item)
    setDeparture('')
    setCheckoutError('')
    setSuccess('')
  }
  async function checkout(event) {
    event.preventDefault()
    if (saving || !selected || selected.actual_check_out) return
    if (!departure || departure <= selected.check_in) { setCheckoutError('Дата выезда должна быть позже даты заселения.'); return }
    setSaving(true)
    setCheckoutError('')
    try {
      await api.post(`/api/accommodations/${selected.id}/check-out/`, { actual_check_out: departure })
      setSelected(null)
      setTab('history')
      setSuccess('Гости успешно выселены.')
      refresh()
    } catch (error) { setCheckoutError(getErrorMessage(error)) }
    finally { setSaving(false) }
  }
  // Завершённость определяет Django, остальные статусы уточняются по местной дате.
  function status(item) {
    if (item.actual_check_out) return { label: 'Выселен', color: 'default' }
    if (item.check_in > today) return { label: 'Запланировано', color: 'primary' }
    if (item.planned_check_out <= today) return { label: 'Ожидает выезда', color: 'warning' }
    return { label: 'Проживает', color: 'success' }
  }
  function table(items, history = false) {
    return <TableContainer><Table aria-label={history ? 'История проживаний' : 'Текущие заселения'} sx={{ minWidth: 900 }}>
      <TableHead><TableRow>{['Номер гостиницы', 'Гости', 'Дата заселения', 'Планируемый выезд', ...(history ? ['Фактический выезд'] : []), 'Статус', ...(!history ? ['Действия'] : [])].map(label => <TableCell key={label}>{label}</TableCell>)}</TableRow></TableHead>
      <TableBody>{items.map(item => <TableRow key={item.id} hover>
        <TableCell>{roomNumber(item)}</TableCell><TableCell sx={{ minWidth: 220 }}>{guestNames(item)}</TableCell>
        <TableCell>{formatDate(item.check_in)}</TableCell><TableCell>{formatDate(item.planned_check_out)}</TableCell>
        {history && <TableCell>{formatDate(item.actual_check_out)}</TableCell>}
        <TableCell><Chip size="small" label={status(item).label} color={status(item).color} variant="outlined" /></TableCell>
        {!history && <TableCell><Button onClick={() => openCheckout(item)}>Выселить</Button></TableCell>}
      </TableRow>)}</TableBody>
    </Table></TableContainer>
  }
  const active = data.accommodations.filter(item => !item.actual_check_out)
  const history = data.accommodations.filter(item => item.actual_check_out)
  const query = search.trim().toLocaleLowerCase('ru-RU').replace(/\s+/g, ' ')
  const items = (tab === 'active' ? active : history).filter(item => `${roomNumber(item)} ${guestNames(item)}`.toLocaleLowerCase('ru-RU').includes(query))
  return <>
    <Box sx={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'start', gap: 2, mb: 3 }}>
      <Box><Typography component="h1" variant="h4" gutterBottom>Заселения</Typography><Typography color="text.secondary">Управление проживанием гостей</Typography></Box>
      <Button variant="contained" disabled={loading || Boolean(error)} onClick={() => { setSuccess(''); setInitialRoom(null); setCheckInOpen(true) }}>Новое заселение</Button>
    </Box>
    {success && <Alert severity="success" onClose={() => setSuccess('')} sx={{ mb: 3 }}>{success}</Alert>}
    {loading && <Box role="status" sx={{ py: 3 }}><CircularProgress size={28} aria-label="Загрузка заселений" /></Box>}
    {error && <Stack spacing={2} sx={{ mb: 3 }}><Alert severity="error">{error}</Alert><Button onClick={refresh} sx={{ alignSelf: 'start' }}>Повторить загрузку</Button></Stack>}
    {!loading && !error && <Card><CardContent>
      <Tabs value={tab} onChange={(_, value) => setTab(value)} aria-label="Состояние заселений" variant="scrollable" scrollButtons="auto" allowScrollButtonsMobile sx={{ borderBottom: '1px solid', borderColor: 'divider', mb: 3 }}>
        <Tab id="active-tab" aria-controls="accommodations-panel" value="active" label={`Активные (${active.length})`} />
        <Tab id="history-tab" aria-controls="accommodations-panel" value="history" label={`Завершённые (${history.length})`} />
      </Tabs>
      <Box role="tabpanel" id="accommodations-panel" aria-labelledby={tab === 'active' ? 'active-tab' : 'history-tab'}>
        <TextField label="Поиск по номеру или гостю" value={search} onChange={e => setSearch(e.target.value)} sx={{ mb: 3, maxWidth: 540 }} />
        {items.length ? table(items, tab === 'history') : <Alert severity="info">{query ? 'По вашему запросу заселения не найдены' : tab === 'active' ? 'Сейчас в гостинице нет активных заселений' : 'Завершённых проживаний пока нет.'}</Alert>}
      </Box>
    </CardContent></Card>}
    <Dialog open={checkInOpen && !loading && !error} fullWidth maxWidth="sm" aria-labelledby="check-in-title">
      <DialogTitle id="check-in-title">Новое заселение</DialogTitle>
      <DialogContent><CheckInForm initialRoom={initialRoom} rooms={data.rooms} guests={data.guests} accommodations={data.accommodations} onCancel={() => setCheckInOpen(false)} onCreated={() => { setCheckInOpen(false); setTab('active'); setSearch(''); setSuccess('Гости успешно заселены.'); refresh() }} /></DialogContent>
    </Dialog>
    <Dialog open={Boolean(selected)} onClose={() => { if (!saving) setSelected(null) }} fullWidth maxWidth="sm" aria-labelledby="check-out-title">
      <Box component="form" onSubmit={checkout}>
        <DialogTitle id="check-out-title">Подтверждение выселения</DialogTitle>
        <DialogContent>{selected && <Stack spacing={2} sx={{ pt: 1 }}>
          <Typography>Вы действительно хотите выселить гостей из номера {roomNumber(selected)}?</Typography>
          <Typography sx={{ overflowWrap: 'anywhere' }}>{guestNames(selected)}</Typography>
          <TextField label="Фактическая дата выезда" name="actual_check_out" type="date" value={departure} onChange={e => setDeparture(e.target.value)} required disabled={saving} slotProps={{ inputLabel: { shrink: true } }} />
          {checkoutError && <Alert severity="error">{checkoutError}</Alert>}
        </Stack>}</DialogContent>
        <DialogActions><Button onClick={() => setSelected(null)} disabled={saving}>Отмена</Button><Button type="submit" variant="contained" disabled={saving}>{saving ? 'Выселение…' : 'Выселить'}</Button></DialogActions>
      </Box>
    </Dialog>
  </>
}
