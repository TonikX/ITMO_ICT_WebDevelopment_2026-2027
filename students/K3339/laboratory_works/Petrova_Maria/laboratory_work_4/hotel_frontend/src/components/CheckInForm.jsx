import { useState } from 'react'
import { Alert, Autocomplete, Button, MenuItem, Stack, TextField, Typography } from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'

export default function CheckInForm({ initialRoom, rooms, guests, accommodations, onCreated, onCancel }) {
  const [roomId, setRoomId] = useState(() => rooms.find(item => item.id === initialRoom)?.id ?? '')
  const [selectedGuests, setSelectedGuests] = useState([])
  const [arrival, setArrival] = useState('')
  const [departure, setDeparture] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const room = rooms.find(item => item.id === roomId)
  const validDates = arrival && departure && departure > arrival
  // Это подсказка по загруженным датам; окончательную проверку выполняет Django.
  function unavailable(id) {
    return validDates && accommodations.some(item => item.room === id && item.check_in < departure && (item.actual_check_out || item.planned_check_out) > arrival)
  }
  async function submit(event) {
    event.preventDefault()
    if (saving) return
    setError('')
    if (!room || !selectedGuests.length) { setError('Выберите номер и хотя бы одного гостя.'); return }
    if (!validDates) { setError('Дата выезда должна быть позже даты заселения.'); return }
    if (selectedGuests.length > room.capacity) { setError('Количество гостей превышает вместимость номера.'); return }
    if (unavailable(room.id)) { setError('Номер занят на выбранные даты. Выберите другой номер или даты.'); return }
    setSaving(true)
    try {
      await api.post('/api/check-in/', { room: room.id, guests: selectedGuests.map(guest => guest.id), check_in: arrival, planned_check_out: departure })
      onCreated()
    } catch (error) { setError(getErrorMessage(error)) }
    finally { setSaving(false) }
  }
  return <Stack component="form" spacing={2} onSubmit={submit} sx={{ pt: 1 }}>
    <TextField label="Дата заселения" name="check_in" type="date" value={arrival} onChange={e => setArrival(e.target.value)} required disabled={saving} slotProps={{ inputLabel: { shrink: true } }} />
    <TextField label="Планируемая дата выезда" name="planned_check_out" type="date" value={departure} onChange={e => setDeparture(e.target.value)} required disabled={saving} slotProps={{ inputLabel: { shrink: true } }} />
    <TextField select label="Номер гостиницы" value={roomId} onChange={e => setRoomId(e.target.value)} required disabled={saving} helperText="Доступность проверяется на выбранные даты. Занятость на сегодня указана отдельно.">
      {rooms.map(item => <MenuItem key={item.id} value={item.id} disabled={Boolean(unavailable(item.id))}>{item.number} — {item.room_type_name}, мест: {item.capacity}{unavailable(item.id) ? ' · занят на выбранные даты' : item.is_occupied ? ' · занят сегодня' : ''}</MenuItem>)}
    </TextField>
    <Autocomplete multiple options={guests} getOptionKey={guest => guest.id} value={selectedGuests} onChange={(_, value) => setSelectedGuests(value)} disabled={saving} isOptionEqualToValue={(option, value) => option.id === value.id} getOptionLabel={guest => [guest.last_name, guest.first_name, guest.middle_name].filter(Boolean).join(' ') + ' · №' + guest.id} noOptionsText="Гости не найдены" renderInput={params => <TextField {...params} label="Гости" helperText={room ? `Вместимость номера: ${room.capacity}. Выбрано гостей: ${selectedGuests.length}` : 'Можно выбрать нескольких гостей'} />} />
    {(!rooms.length || !guests.length) && <Alert severity="info">Для заселения нужны номера и зарегистрированные гости.</Alert>}
    <Typography variant="body2" color="text.secondary">Стоимость проживания определяется сервером по тарифу номера.</Typography>
    {error && <Alert severity="error">{error}</Alert>}
    <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1}>
      <Button type="submit" variant="contained" disabled={saving || !rooms.length || !guests.length}>{saving ? 'Заселение…' : 'Заселить'}</Button>
      <Button onClick={onCancel} disabled={saving}>Отмена</Button>
    </Stack>
  </Stack>
}
