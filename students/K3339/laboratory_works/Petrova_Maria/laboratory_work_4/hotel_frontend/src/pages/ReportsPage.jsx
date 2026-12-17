import { useEffect, useRef, useState } from 'react'
import {
  Alert, Box, Button, Card, CardContent, CircularProgress, MenuItem, Stack, Table,
  TableBody, TableCell, TableContainer, TableHead, TableRow, TextField, Typography,
} from '@mui/material'
import api, { getErrorMessage } from '../services/api.js'

const currency = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })

export default function ReportsPage() {
  const [year, setYear] = useState(() => String(new Date().getFullYear()))
  const [quarter, setQuarter] = useState(() => Math.floor(new Date().getMonth() / 3) + 1)
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const request = useRef(null)

  useEffect(() => () => request.current?.abort(), [])

  const validYear = /^\d{1,4}$/.test(year) && Number(year) >= 1 && Number(year) <= 9998

  function changePeriod(setValue, value) {
    setValue(value)
    setReport(null)
    setError('')
  }

  async function generateReport(event) {
    event.preventDefault()
    if (loading || !validYear) return
    const controller = new AbortController()
    request.current = controller
    setLoading(true)
    setError('')
    setReport(null)
    try {
      const response = await api.get('/api/reports/quarterly/', {
        params: { year: Number(year), quarter },
        signal: controller.signal,
      })
      setReport(response.data)
    } catch (error) {
      if (!controller.signal.aborted) setError(getErrorMessage(error))
    } finally {
      if (!controller.signal.aborted) setLoading(false)
    }
  }

  // Номера и этажи приходят даже за квартал без проживаний.
  const emptyPeriod = report && Number(report.total_revenue) === 0 &&
    report.rooms.every(room => room.guest_count === 0 && Number(room.revenue) === 0)

  return <>
    <Typography component="h1" variant="h4" gutterBottom>Отчёты гостиницы</Typography>
    <Typography color="text.secondary" sx={{ mb: 3 }}>Статистика работы гостиницы за выбранный период</Typography>

    <Card sx={{ mb: 3 }}><CardContent>
      <Stack component="form" direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ alignItems: { sm: 'flex-start' } }} onSubmit={generateReport}>
        <TextField label="Год" type="number" value={year} onChange={event => changePeriod(setYear, event.target.value)}
          required disabled={loading} error={Boolean(year) && !validYear} helperText="От 1 до 9998"
          slotProps={{ htmlInput: { min: 1, max: 9998, step: 1 } }} sx={{ maxWidth: { sm: 150 } }} />
        <TextField select label="Квартал" value={quarter} onChange={event => changePeriod(setQuarter, event.target.value)}
          disabled={loading} sx={{ maxWidth: { sm: 170 } }}>
          {[1, 2, 3, 4].map(value => <MenuItem key={value} value={value}>{value} квартал</MenuItem>)}
        </TextField>
        <Button type="submit" variant="contained" disabled={loading || !validYear} sx={{ flexShrink: 0 }}>Сформировать отчёт</Button>
      </Stack>
    </CardContent></Card>

    {loading && <Box role="status"><CircularProgress size={28} aria-label="Формирование отчёта" /></Box>}
    {error && <Alert severity="error">{error}</Alert>}
    {report && <Stack spacing={3}>
      <Card><CardContent>
        <Typography component="h2" variant="h6">{report.quarter} квартал, {report.year} год</Typography>
        <Typography color="text.secondary" sx={{ mt: 2 }}>Общая выручка</Typography>
        <Typography variant="h6">{currency.format(report.total_revenue)}</Typography>
      </CardContent></Card>
      {emptyPeriod && <Alert severity="info">За выбранный квартал нет данных о проживании и выручке.</Alert>}
      {report.rooms.length > 0 && <Card>
        <Typography component="h2" variant="h6" sx={{ p: 2 }}>По номерам</Typography>
        <TableContainer>
          <Table aria-label="Отчёт по номерам" sx={{ minWidth: 420 }}>
            <TableHead><TableRow>
              <TableCell>ID</TableCell><TableCell>Номер</TableCell><TableCell align="right">Уникальные гости</TableCell><TableCell align="right">Выручка</TableCell>
            </TableRow></TableHead>
            <TableBody>{report.rooms.map(room => <TableRow key={room.room_id} hover>
              <TableCell>{room.room_id}</TableCell><TableCell>{room.room_number}</TableCell><TableCell align="right">{room.guest_count}</TableCell>
              <TableCell align="right">{currency.format(room.revenue)}</TableCell>
            </TableRow>)}</TableBody>
          </Table>
        </TableContainer>
      </Card>}
      {report.floors.length > 0 && <Card>
        <Typography component="h2" variant="h6" sx={{ p: 2 }}>По этажам</Typography>
        <TableContainer>
          <Table aria-label="Отчёт по этажам">
            <TableHead><TableRow><TableCell>ID</TableCell><TableCell>Этаж</TableCell><TableCell align="right">Количество номеров</TableCell></TableRow></TableHead>
            <TableBody>{report.floors.map(floor => <TableRow key={floor.floor_id} hover>
              <TableCell>{floor.floor_id}</TableCell><TableCell>{floor.floor_number}</TableCell><TableCell align="right">{floor.room_count}</TableCell>
            </TableRow>)}</TableBody>
          </Table>
        </TableContainer>
      </Card>}
    </Stack>}
  </>
}
