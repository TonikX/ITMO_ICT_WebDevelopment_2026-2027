import { useEffect, useState } from 'react'
import { Alert, Box, CircularProgress, MenuItem, TextField, Typography } from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'
import RoomList from '../components/RoomList.jsx'

export default function RoomsPage() {
  const [rooms, setRooms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [floor, setFloor] = useState('')
  const [type, setType] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    api.get('/api/rooms/', { signal: controller.signal })
      .then(response => setRooms(response.data))
      .catch(error => { if (!controller.signal.aborted) setError(getErrorMessage(error)) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [])
  const floors = [...new Set(rooms.map(room => room.floor_number))].sort((a, b) => a - b)
  const types = [...new Set(rooms.map(room => room.room_type_name))]
  const filtered = rooms.filter(room => (!floor || room.floor_number === floor) && (!type || room.room_type_name === type))
  return <>
    <Typography component="h1" variant="h4" gutterBottom>Номера гостиницы</Typography>
    <Typography color="text.secondary" sx={{ mb: 3 }}>Номерной фонд и текущая занятость</Typography>
    {loading && <Box role="status" sx={{ py: 3 }}><CircularProgress size={28} aria-label="Загрузка номеров" /></Box>}
    {error && <Alert severity="error">{error}</Alert>}
    {!loading && !error && <>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 2, mb: 3 }}>
        <TextField select label="Этаж" value={floor} onChange={e => setFloor(e.target.value)} sx={{ width: { xs: '100%', sm: 240 } }}><MenuItem value="">Все этажи</MenuItem>{floors.map(value => <MenuItem key={value} value={value}>{value}</MenuItem>)}</TextField>
        <TextField select label="Тип номера" value={type} onChange={e => setType(e.target.value)} sx={{ width: { xs: '100%', sm: 280 } }}><MenuItem value="">Все типы</MenuItem>{types.map(value => <MenuItem key={value} value={value}>{value}</MenuItem>)}</TextField>
      </Box>
      {rooms.length === 0 ? <Alert severity="info">Номеров пока нет.</Alert> : filtered.length === 0 ? <Alert severity="info">Номеров с выбранными параметрами нет.</Alert> : <RoomList rooms={filtered} />}
    </>}
  </>
}
