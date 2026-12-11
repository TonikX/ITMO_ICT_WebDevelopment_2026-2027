import { useEffect, useState } from "react"
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from "@mui/material"
import { Link, useNavigate, useParams } from "react-router-dom"

import api from "../../api"
import Page from "../../components/Page/Page"
import { useAuth } from "../../context/AuthContext/AuthContext"

function DoctorDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const [doctor, setDoctor] = useState(null)
  const [services, setServices] = useState([])
  const [patients, setPatients] = useState([])
  const [patientId, setPatientId] = useState("")
  const [serviceId, setServiceId] = useState("")
  const [visitedAt, setVisitedAt] = useState("")
  const [message, setMessage] = useState("")
  const [error, setError] = useState("")
  const [bookError, setBookError] = useState("")

  useEffect(() => {
    async function load() {
      try {
        const doctorRes = await api.get(`/doctors/${id}/`)
        setDoctor(doctorRes.data)
        const specialty = doctorRes.data.specialty
        const servicesRes = await api.get("/services/", {
          params: { search: specialty },
        })
        const list = servicesRes.data.results ?? servicesRes.data
        const options = list.filter(
          (item) => item.specialty.toLowerCase() === specialty.toLowerCase(),
        )
        setServices(options)
        if (options[0]) {
          setServiceId(String(options[0].id))
        }
      } catch {
        setError("Не удалось загрузить карточку врача")
      }
    }

    load()
  }, [id])

  const canBookSelf = Boolean(user?.is_patient && !user.is_staff && !user.is_doctor)
  const canAssign = Boolean(user?.is_staff || user?.is_doctor)

  useEffect(() => {
    if (!canAssign) {
      return
    }
    api
      .get("/patients/")
      .then((response) => {
        const list = response.data.results ?? response.data
        setPatients(list)
        if (list[0]) {
          setPatientId(String(list[0].id))
        }
      })
      .catch(() => setBookError("Не удалось загрузить пациентов"))
  }, [canAssign])

  async function handleBook(event) {
    event.preventDefault()
    setBookError("")
    setMessage("")

    if (!user) {
      navigate("/login")
      return
    }
    if (!canBookSelf && !canAssign) {
      navigate("/profile")
      return
    }
    if (!serviceId || !visitedAt) {
      setBookError("Выберите услугу и время.")
      return
    }
    if (canAssign && !patientId) {
      setBookError("Выберите пациента.")
      return
    }

    const payload = {
      service: Number(serviceId),
      visited_at: visitedAt,
    }
    if (canBookSelf) {
      payload.doctor = Number(id)
    } else {
      payload.patient = Number(patientId)
      if (user.is_staff) {
        payload.doctor = Number(id)
      }
    }

    try {
      await api.post("/appointments/", payload)
      setMessage(canBookSelf ? "Вы записаны на приём" : "Пациент записан на приём")
      setVisitedAt("")
    } catch {
      setBookError("Не удалось записаться. Проверьте дату и услугу.")
    }
  }

  if (error) {
    return (
      <Page>
        <Alert severity="error">{error}</Alert>
      </Page>
    )
  }

  if (!doctor) {
    return <Page title="Врач" subtitle="Загрузка..." />
  }

  return (
    <Page title={doctor.full_name} subtitle={doctor.specialty}>
      <Button component={Link} to="/" sx={{ mb: 2 }}>
        К списку врачей
      </Button>

      <Box
        sx={{
          display: "grid",
          gap: 3,
          alignItems: "start",
          gridTemplateColumns: { xs: "1fr", md: "1fr 1fr 1fr" },
        }}
      >
        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>Сведения</Typography>
            <Typography variant="body2">Образование: {doctor.education}</Typography>
            <Typography variant="body2">Дата рождения: {doctor.birth_date}</Typography>
            <Typography variant="body2">Работает с: {doctor.work_start}</Typography>
            <Typography variant="body2">
              Трудовой договор: {doctor.contract_number} от {doctor.contract_date}
            </Typography>
          </CardContent>
        </Card>

        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1 }}>График</Typography>
            <Stack spacing={1}>
              {doctor.schedules?.map((item) => (
                <Stack key={item.id} direction="row" spacing={1} sx={{ alignItems: "center" }}>
                  <Typography sx={{ flexGrow: 1 }}>{item.weekday_display}</Typography>
                  <Chip
                    size="small"
                    label={item.is_working ? "Рабочий" : "Выходной"}
                    color={item.is_working ? "success" : "default"}
                  />
                </Stack>
              ))}
            </Stack>
          </CardContent>
        </Card>

        <Card>
          <CardContent>
            <Typography variant="h6" sx={{ mb: 1.5 }}>Записаться на приём</Typography>
            <Typography color="text.secondary" sx={{ mb: 2 }}>
              {!user && "Войдите, чтобы записаться."}
              {user && !canBookSelf && !canAssign && "Сначала оформите медкарту."}
              {canBookSelf && "Выберите услугу и удобное время."}
              {canAssign && "Выберите пациента, услугу и время."}
            </Typography>
            <Stack component="form" spacing={2.5} onSubmit={handleBook}>
              {canAssign && (
                <TextField
                  select
                  label="Пациент"
                  value={patientId}
                  onChange={(event) => setPatientId(event.target.value)}
                >
                  {patients.map((item) => (
                    <MenuItem key={item.id} value={String(item.id)}>
                      {item.full_name}
                    </MenuItem>
                  ))}
                </TextField>
              )}
              <TextField
                select
                label="Услуга"
                value={serviceId}
                onChange={(event) => setServiceId(event.target.value)}
              >
                {services.map((item) => (
                  <MenuItem key={item.id} value={String(item.id)}>
                    {item.name} — {item.price} ₽
                  </MenuItem>
                ))}
              </TextField>
              <TextField
                label="Дата и время"
                type="datetime-local"
                value={visitedAt}
                onChange={(event) => setVisitedAt(event.target.value)}
                slotProps={{ inputLabel: { shrink: true } }}
              />
              {canBookSelf || canAssign ? (
                <Button type="submit" variant="contained">
                  {canAssign ? "Записать" : "Записаться"}
                </Button>
              ) : !user ? (
                <Button component={Link} to="/login" variant="contained">Войти, чтобы записаться</Button>
              ) : (
                <Button component={Link} to="/profile" variant="contained">Оформить медкарту</Button>
              )}
              {message && <Alert severity="success">{message}</Alert>}
              {bookError && <Alert severity="error">{bookError}</Alert>}
            </Stack>
          </CardContent>
        </Card>
      </Box>
    </Page>
  )
}

export default DoctorDetailPage
