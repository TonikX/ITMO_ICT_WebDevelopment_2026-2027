import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { Alert, Box, Button, CircularProgress, Dialog, DialogContent, DialogTitle, TextField, Typography } from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'
import GuestList from '../components/GuestList.jsx'
import GuestForm from '../components/GuestForm.jsx'

export default function GuestsPage() {
  const [search, setSearch] = useState('')
  const [guests, setGuests] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [reload, setReload] = useState(0)
  const location = useLocation()
  const navigate = useNavigate()
  const open = location.hash === '#add-guest'
  function closeDialog() { navigate('/guests', { replace: true }) }
  useEffect(() => {
    const controller = new AbortController()
    api.get('/api/guests/', { signal: controller.signal })
      .then(response => setGuests(response.data))
      .catch(error => { if (!controller.signal.aborted) setError(getErrorMessage(error)) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [reload])
  function handleGuestCreated() {
    setSearch('')
    closeDialog()
    setSuccess('Гость успешно добавлен.')
    setLoading(true); setError(''); setReload(value => value + 1)
  }
  const query = search.trim().toLocaleLowerCase('ru-RU').replace(/\s+/g, ' ')
  const filtered = guests.filter(guest => [guest.last_name, guest.first_name, guest.middle_name].filter(Boolean).join(' ').toLocaleLowerCase('ru-RU').includes(query))
  return <>
    <Box sx={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'start', gap: 2, mb: 3 }}>
      <Box><Typography component="h1" variant="h4" gutterBottom>Гости гостиницы</Typography><Typography color="text.secondary">Список гостей и регистрация новых записей</Typography></Box>
      <Button variant="contained" onClick={() => { setSuccess(''); navigate('/guests#add-guest') }}>Добавить гостя</Button>
    </Box>
    {success && <Alert severity="success" onClose={() => setSuccess('')} sx={{ mb: 3 }}>{success}</Alert>}
    <TextField label="Поиск по ФИО" value={search} onChange={e => setSearch(e.target.value)} sx={{ mb: 3 }} />
    {loading && <Box role="status" sx={{ py: 3 }}><CircularProgress size={28} aria-label="Загрузка гостей" /></Box>}
    {error && <Alert severity="error">{error}</Alert>}
    {!loading && !error && (filtered.length ? <GuestList guests={filtered} /> : <Alert severity="info">{query ? 'По вашему запросу гости не найдены' : 'Гостей пока нет.'}</Alert>)}
    <Dialog open={open} fullWidth maxWidth="sm" aria-labelledby="add-guest-title">
      <DialogTitle id="add-guest-title">Добавить гостя</DialogTitle>
      <DialogContent><GuestForm onGuestCreated={handleGuestCreated} onCancel={closeDialog} /></DialogContent>
    </Dialog>
  </>
}
