import { useEffect, useState } from "react"
import { Alert, Box, Button, Card, CardContent, MenuItem, Stack, TextField, Typography } from "@mui/material"
import { Navigate } from "react-router-dom"

import api from "../../api"
import Page from "../../components/Page/Page"
import { useAuth } from "../../context/AuthContext/AuthContext"

const weekdays = [
  ["0", "Понедельник"],
  ["1", "Вторник"],
  ["2", "Среда"],
  ["3", "Четверг"],
  ["4", "Пятница"],
  ["5", "Суббота"],
  ["6", "Воскресенье"],
]

function Rows({ items, renderItem }) {
  if (!items?.length) {
    return <Typography color="text.secondary">Нет данных</Typography>
  }
  return <Stack spacing={1}>{items.map(renderItem)}</Stack>
}

function AnalyticsPage() {
  const { user, loading: authLoading } = useAuth()
  const [doctors, setDoctors] = useState([])
  const [doctorId, setDoctorId] = useState("")
  const [weekday, setWeekday] = useState("0")
  const [dateFrom, setDateFrom] = useState("")
  const [dateTo, setDateTo] = useState("")
  const [doctorPatients, setDoctorPatients] = useState([])
  const [entPatients, setEntPatients] = useState([])
  const [byWeekday, setByWeekday] = useState([])
  const [byDate, setByDate] = useState([])
  const [costs, setCosts] = useState({ by_day: [], by_doctor: [] })
  const [paidPatients, setPaidPatients] = useState([])
  const [report, setReport] = useState([])
  const [error, setError] = useState("")

  useEffect(() => {
    if (!user) {
      return
    }

    async function bootstrap() {
      const doctorsRes = await api.get("/doctors/")
      const list = doctorsRes.data.results ?? doctorsRes.data
      setDoctors(list)
      if (list[0]) {
        setDoctorId(String(list[0].id))
      }
    }

    bootstrap().catch(() => setError("Не удалось загрузить врачей"))
  }, [user])

  async function loadAnalytics() {
    setError("")

    try {
      const [doctorPatientsRes, entRes, weekdayRes, datesRes, costsRes, paidRes] = await Promise.all([
        api.get("/analytics/doctor-patients/", { params: { doctor: doctorId || undefined } }),
        api.get("/analytics/ent-patients/"),
        api.get("/analytics/doctors-by-weekday/", { params: { weekday } }),
        api.get("/analytics/appointments-by-date/"),
        api.get("/analytics/costs/"),
        api.get("/analytics/paid-patients/"),
      ])

      setDoctorPatients(doctorPatientsRes.data)
      setEntPatients(entRes.data)
      setByWeekday(weekdayRes.data)
      setByDate(datesRes.data)
      setCosts(costsRes.data)
      setPaidPatients(paidRes.data)

      if (user.is_staff) {
        const reportRes = await api.get("/analytics/doctors-report/", {
          params: { from: dateFrom || undefined, to: dateTo || undefined },
        })
        setReport(reportRes.data)
      }
    } catch {
      setError("Не удалось загрузить аналитику")
    }
  }

  useEffect(() => {
    if (user && doctorId) {
      loadAnalytics()
    }
  }, [user, doctorId, weekday])

  if (authLoading) {
    return <Page title="Аналитика" subtitle="Загрузка..." />
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (!user.is_staff) {
    return <Navigate to="/" replace />
  }

  return (
    <Page title="Аналитика" subtitle="Запросы и отчёт по работе врачей из варианта задания.">
      <Stack direction={{ xs: "column", md: "row" }} spacing={2} sx={{ mb: 3, alignItems: { md: "flex-end" } }}>
        <TextField select label="Врач" value={doctorId} onChange={(event) => setDoctorId(event.target.value)} fullWidth>
          {doctors.map((doctor) => (
            <MenuItem key={doctor.id} value={String(doctor.id)}>{doctor.full_name}</MenuItem>
          ))}
        </TextField>
        <TextField select label="День недели" value={weekday} onChange={(event) => setWeekday(event.target.value)} fullWidth>
          {weekdays.map(([value, label]) => (
            <MenuItem key={value} value={value}>{label}</MenuItem>
          ))}
        </TextField>
        <TextField label="Отчёт с" type="date" value={dateFrom} onChange={(event) => setDateFrom(event.target.value)} slotProps={{ inputLabel: { shrink: true } }} fullWidth />
        <TextField label="Отчёт по" type="date" value={dateTo} onChange={(event) => setDateTo(event.target.value)} slotProps={{ inputLabel: { shrink: true } }} fullWidth />
        <Button variant="contained" onClick={loadAnalytics}>Обновить</Button>
      </Stack>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Box sx={{ display: "grid", gap: 3, gridTemplateColumns: { xs: "1fr", md: "1fr 1fr" } }}>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Пациенты выбранного врача</Typography>
            <Rows items={doctorPatients} renderItem={(item, index) => (
              <Typography key={`${item.patient}-${index}`}>{item.patient} · {new Date(item.visited_at).toLocaleString("ru-RU")} · {item.cost} ₽</Typography>
            )} />
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>ЛОР, год рождения &gt; 1987</Typography>
            <Rows items={entPatients} renderItem={(item) => (
              <Typography key={item.phone}>{item.full_name} · {item.phone}</Typography>
            )} />
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Врачи в выбранный день</Typography>
            <Rows items={byWeekday} renderItem={(item) => (
              <Typography key={item.id}>{item.full_name} · {item.specialty}</Typography>
            )} />
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Приёмы по датам</Typography>
            <Rows items={byDate} renderItem={(item) => (
              <Typography key={item.day}>{item.day}: {item.total}</Typography>
            )} />
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Суммы по дням</Typography>
            <Rows items={costs.by_day} renderItem={(item) => (
              <Typography key={item.day}>{item.day}: {item.total_cost} ₽</Typography>
            )} />
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Суммы по врачам</Typography>
            <Rows items={costs.by_doctor} renderItem={(item) => (
              <Typography key={item.doctor_id}>{item.doctor__last_name} {item.doctor__first_name}: {item.total_cost} ₽</Typography>
            )} />
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Оплатившие пациенты</Typography>
            <Rows items={paidPatients} renderItem={(item) => (
              <Typography key={item.id}>{item.full_name} · {item.phone}</Typography>
            )} />
          </CardContent>
        </Card>
        <Card sx={{ gridColumn: { md: "1 / -1" } }}>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Отчёт по врачам</Typography>
            <Stack spacing={2.5}>
              {report.map((item) => (
                <Box key={item.doctor}>
                  <Typography fontWeight={600} sx={{ mb: 0.5 }}>
                    {item.doctor} · доход {item.total_income} ₽
                  </Typography>
                  <Stack spacing={0.5}>
                    {item.patients.map((visit, index) => (
                      <Typography key={`${item.doctor}-${index}`} variant="body2">
                        {visit.patient} · {visit.diagnosis} · {visit.cost} ₽
                      </Typography>
                    ))}
                  </Stack>
                </Box>
              ))}
              {report.length === 0 && <Typography color="text.secondary">Нет данных</Typography>}
            </Stack>
          </CardContent>
        </Card>
      </Box>
    </Page>
  )
}

export default AnalyticsPage
