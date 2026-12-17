import { useState } from 'react'
import { Alert, Box, Button, Stack, TextField } from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'

const emptyForm = { last_name: '', first_name: '', middle_name: '', passport_series: '', passport_number: '', arrival_city: '' }
const fields = [
  ['last_name', 'Фамилия', 100], ['first_name', 'Имя', 100], ['middle_name', 'Отчество (необязательно)', 100],
  ['passport_series', 'Серия паспорта', 10], ['passport_number', 'Номер паспорта', 20], ['arrival_city', 'Город прибытия', 100],
]

export default function GuestForm({ onGuestCreated, onCancel }) {
  const [form, setForm] = useState(emptyForm)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  function change(event) { setForm({ ...form, [event.target.name]: event.target.value }) }
  async function submit(event) {
    event.preventDefault()
    if (fields.some(([name]) => name !== 'middle_name' && !form[name].trim())) {
      setError('Заполните обязательные поля без пустых значений.')
      return
    }
    setSaving(true); setError('')
    try {
      await api.post('/api/guests/', form)
      setForm(emptyForm)
      onGuestCreated()
    } catch (error) { setError(getErrorMessage(error)) }
    finally { setSaving(false) }
  }
  return <Box sx={{ pt: 1 }}>
    <Box component="form" onSubmit={submit}>
      <Stack spacing={2}>
        {fields.map(([name, label, maxLength]) => <TextField key={name} name={name} label={label} value={form[name]} onChange={change} required={name !== 'middle_name'} disabled={saving} slotProps={{ htmlInput: { maxLength } }} />)}
        <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1}>
          <Button type="submit" variant="contained" disabled={saving}>{saving ? 'Сохранение…' : 'Добавить гостя'}</Button>
          <Button type="button" onClick={onCancel} disabled={saving}>Отмена</Button>
        </Stack>
      </Stack>
    </Box>
    {error && <Alert severity="error" sx={{ mt: 2 }}>{error}</Alert>}
  </Box>
}
