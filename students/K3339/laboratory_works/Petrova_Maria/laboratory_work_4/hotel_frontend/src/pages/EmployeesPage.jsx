import { useEffect, useState } from 'react'
import {
  Alert, Box, Button, Card, Chip, CircularProgress, Dialog, DialogActions, DialogContent,
  DialogTitle, MenuItem, Stack, Table, TableBody, TableCell, TableContainer, TableHead,
  TableRow, TextField, Typography,
} from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'

const nameFields = [
  ['last_name', 'Фамилия'], ['first_name', 'Имя'], ['middle_name', 'Отчество'],
]
const emptyForm = { last_name: '', first_name: '', middle_name: '', hired_on: '' }

function fullName(employee) {
  return [employee.last_name, employee.first_name, employee.middle_name].filter(Boolean).join(' ')
}

function formatDate(value) {
  return value ? new Date(`${value}T12:00:00`).toLocaleDateString('ru-RU') : '—'
}

export default function EmployeesPage() {
  const [employees, setEmployees] = useState([])
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [reload, setReload] = useState(0)
  const [loadError, setLoadError] = useState('')
  const [success, setSuccess] = useState('')
  const [today, setToday] = useState('')
  const [adding, setAdding] = useState(false)
  const [dismissal, setDismissal] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    api.get('/api/employees/', { signal: controller.signal })
      .then(response => setEmployees(response.data))
      .catch(error => { if (!controller.signal.aborted) setLoadError(getErrorMessage(error)) })
      .finally(() => { if (!controller.signal.aborted) setLoading(false) })
    return () => controller.abort()
  }, [reload])

  function refresh() {
    setLoadError('')
    setLoading(true)
    setReload(value => value + 1)
  }

  function openAdd() {
    setToday(new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Moscow' }))
    setForm(emptyForm)
    setFormError('')
    setSuccess('')
    setAdding(true)
  }

  function openDismissal(employee) {
    setFormError('')
    setSuccess('')
    setDismissal(employee)
  }

  async function createEmployee(event) {
    event.preventDefault()
    if (saving) return
    if (!form.last_name.trim() || !form.first_name.trim()) {
      setFormError('Укажите фамилию и имя сотрудника.')
      return
    }
    setSaving(true)
    setFormError('')
    try {
      await api.post('/api/employees/', form)
      setFilter('all')
      setAdding(false)
      setSuccess('Сотрудник добавлен.')
      refresh()
    } catch (error) {
      setFormError(getErrorMessage(error))
    } finally {
      setSaving(false)
    }
  }

  async function dismissEmployee() {
    if (saving || !dismissal || dismissal.dismissed_on) return
    setSaving(true)
    setFormError('')
    try {
      // Если не передать дату, Django использует сегодняшнюю дату гостиницы.
      await api.post(`/api/employees/${dismissal.id}/dismiss/`, {})
      setFilter('all')
      setDismissal(null)
      setSuccess('Сотрудник уволен.')
      refresh()
    } catch (error) {
      setFormError(getErrorMessage(error))
    } finally {
      setSaving(false)
    }
  }

  const visible = employees.filter(employee =>
    filter === 'all' || Boolean(employee.dismissed_on) === (filter === 'dismissed'),
  )

  return <>
    <Box sx={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'start', gap: 2, mb: 3 }}>
      <Box>
        <Typography component="h1" variant="h4" gutterBottom>Сотрудники гостиницы</Typography>
        <Typography color="text.secondary">Учёт сотрудников и управление персоналом</Typography>
      </Box>
      <Button variant="contained" onClick={openAdd}>Добавить сотрудника</Button>
    </Box>

    {success && <Alert severity="success" onClose={() => setSuccess('')} sx={{ mb: 3 }}>{success}</Alert>}
    <TextField select label="Статус сотрудника" value={filter} onChange={event => setFilter(event.target.value)} sx={{ mb: 3, maxWidth: 280 }}>
      <MenuItem value="all">Все</MenuItem>
      <MenuItem value="active">Действующие</MenuItem>
      <MenuItem value="dismissed">Уволенные</MenuItem>
    </TextField>
    {loading && <Box role="status"><CircularProgress size={28} aria-label="Загрузка сотрудников" /></Box>}
    {loadError && <Stack spacing={1}>
      <Alert severity="error">{loadError}</Alert>
      <Button onClick={refresh} sx={{ alignSelf: 'start' }}>Повторить загрузку</Button>
    </Stack>}
    {!loading && !loadError && (visible.length ? <Card>
      <TableContainer>
        <Table aria-label="Сотрудники гостиницы" sx={{ minWidth: 680 }}>
          <TableHead><TableRow>
            <TableCell>ФИО</TableCell>
            <TableCell>Дата приёма</TableCell>
            <TableCell>Дата увольнения</TableCell>
            <TableCell>Статус</TableCell>
            <TableCell>Действия</TableCell>
          </TableRow></TableHead>
          <TableBody>{visible.map(employee => <TableRow key={employee.id} hover>
            <TableCell>{fullName(employee)}</TableCell>
            <TableCell>{formatDate(employee.hired_on)}</TableCell>
            <TableCell>{formatDate(employee.dismissed_on)}</TableCell>
            <TableCell>
              <Chip size="small" variant="outlined" color={employee.dismissed_on ? 'default' : 'success'}
                label={employee.dismissed_on ? 'Уволен' : 'Работает'} />
            </TableCell>
            <TableCell>{!employee.dismissed_on && <Button onClick={() => openDismissal(employee)}>Уволить</Button>}</TableCell>
          </TableRow>)}</TableBody>
        </Table>
      </TableContainer>
    </Card> : <Alert severity="info">{filter === 'all' ? 'Сотрудников пока нет.' : 'Сотрудников с выбранным статусом нет.'}</Alert>)}

    <Dialog open={adding} onClose={() => { if (!saving) setAdding(false) }} fullWidth maxWidth="sm" aria-labelledby="employee-add-title">
      <Box component="form" onSubmit={createEmployee}>
        <DialogTitle id="employee-add-title">Добавить сотрудника</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 1 }}>
            {nameFields.map(([name, label]) => <TextField key={name} name={name} label={label}
              value={form[name]} onChange={event => setForm({ ...form, [name]: event.target.value })}
              required={name !== 'middle_name'} disabled={saving} slotProps={{ htmlInput: { maxLength: 100 } }} />)}
            <TextField name="hired_on" label="Дата приёма" type="date" required disabled={saving}
              value={form.hired_on} onChange={event => setForm({ ...form, hired_on: event.target.value })}
              slotProps={{ inputLabel: { shrink: true }, htmlInput: { max: today } }} />
            {formError && <Alert severity="error">{formError}</Alert>}
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setAdding(false)} disabled={saving}>Отмена</Button>
          <Button type="submit" variant="contained" disabled={saving}>{saving ? 'Сохранение…' : 'Добавить'}</Button>
        </DialogActions>
      </Box>
    </Dialog>

    <Dialog open={Boolean(dismissal)} onClose={() => { if (!saving) setDismissal(null) }} fullWidth maxWidth="sm" aria-labelledby="employee-dismiss-title">
      <DialogTitle id="employee-dismiss-title">Подтверждение увольнения</DialogTitle>
      <DialogContent>
        {dismissal && <Typography sx={{ overflowWrap: 'anywhere', mb: 1 }}>Уволить сотрудника «{fullName(dismissal)}» сегодняшней датой?</Typography>}
        {dismissal?.user && <Alert severity="warning">Связанный аккаунт будет отключён. Назначения на уборку будут завершены.</Alert>}
        {formError && <Alert severity="error">{formError}</Alert>}
      </DialogContent>
      <DialogActions>
        <Button onClick={() => setDismissal(null)} disabled={saving}>Отмена</Button>
        <Button variant="contained" color="error" onClick={dismissEmployee} disabled={saving}>{saving ? 'Увольнение…' : 'Уволить'}</Button>
      </DialogActions>
    </Dialog>
  </>
}
