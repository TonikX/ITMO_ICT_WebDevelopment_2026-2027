import { useEffect, useState } from "react"
import { Alert, Box, Button, MenuItem, Stack, TextField, Typography } from "@mui/material"
import { Navigate } from "react-router-dom"

import AppointmentCard from "../../components/AppointmentCard/AppointmentCard"
import api from "../../api"
import Page from "../../components/Page/Page"
import { useAuth } from "../../context/AuthContext/AuthContext"

const emptyForm = {
  patient: "",
  doctor: "",
  cabinet: "",
  service: "",
  visited_at: "",
  diagnosis: "",
  condition: "",
  recommendations: "",
}

function AppointmentsPage() {
  const { user, loading: authLoading } = useAuth()
  const [appointments, setAppointments] = useState([])
  const [patients, setPatients] = useState([])
  const [doctors, setDoctors] = useState([])
  const [services, setServices] = useState([])
  const [cabinets, setCabinets] = useState([])
  const [form, setForm] = useState(emptyForm)
  const [error, setError] = useState("")
  const [message, setMessage] = useState("")

  const canManage = user?.is_staff || user?.is_doctor
  const canPay = Boolean(user?.is_patient && !user?.is_staff && !user?.is_doctor)
  const canBook = user?.is_patient && !user?.is_staff && !user?.is_doctor

  async function loadAll() {
    const requests = [api.get("/appointments/")]

    if (canManage || canBook) {
      requests.push(api.get("/doctors/"))
    }
    if (canManage) {
      requests.push(api.get("/patients/"), api.get("/cabinets/"))
    }

    const responses = await Promise.all(requests)
    setAppointments(responses[0].data.results ?? responses[0].data)

    let index = 1
    if (canManage || canBook) {
      setDoctors(responses[index].data.results ?? responses[index].data)
      index += 1
    }
    if (canManage) {
      setPatients(responses[index].data.results ?? responses[index].data)
      setCabinets(responses[index + 1].data.results ?? responses[index + 1].data)
    }
  }

  useEffect(() => {
    if (user && (user.is_staff || user.is_doctor || user.is_patient)) {
      loadAll().catch(() => setError("Не удалось загрузить данные"))
    }
  }, [user])

  useEffect(() => {
    const doctorId = form.doctor || (user?.is_doctor && !user?.is_staff ? user.doctor_id : "")
    if (!doctorId) {
      setServices([])
      return
    }

    let cancelled = false

    async function loadServices() {
      const known = doctors.find((item) => String(item.id) === String(doctorId))
      const specialty = known
        ? known.specialty
        : (await api.get(`/doctors/${doctorId}/`)).data.specialty
      const response = await api.get("/services/", { params: { search: specialty } })
      const list = response.data.results ?? response.data
      const options = list.filter(
        (item) => item.specialty.toLowerCase() === specialty.toLowerCase(),
      )
      if (cancelled) {
        return
      }
      setServices(options)
      setForm((prev) => ({
        ...prev,
        service: options.some((item) => String(item.id) === prev.service)
          ? prev.service
          : options[0]
            ? String(options[0].id)
            : "",
      }))
    }

    loadServices().catch(() => setError("Не удалось загрузить услуги"))
    return () => {
      cancelled = true
    }
  }, [form.doctor, doctors, user])

  function setField(name, value) {
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  async function handleCreate(event) {
    event.preventDefault()
    setError("")
    setMessage("")

    try {
      if (canBook) {
        await api.post("/appointments/", {
          doctor: Number(form.doctor),
          service: Number(form.service),
          visited_at: form.visited_at,
        })
        setMessage("Вы записаны на приём")
      } else {
        const payload = {
          patient: Number(form.patient),
          service: Number(form.service),
          cabinet: form.cabinet ? Number(form.cabinet) : null,
          visited_at: form.visited_at,
          diagnosis: form.diagnosis,
          condition: form.condition,
          recommendations: form.recommendations,
        }

        if (user.is_staff) {
          payload.doctor = Number(form.doctor)
        } else {
          payload.doctor = user.doctor_id
        }

        await api.post("/appointments/", payload)
        setMessage("Приём создан")
      }

      setForm(emptyForm)
      await loadAll()
    } catch {
      setError(canBook ? "Не удалось записаться" : "Не удалось создать приём")
    }
  }

  async function handlePay(id) {
    await api.patch(`/appointments/${id}/pay/`)
    await loadAll()
  }

  async function handleDiagnose(id, payload) {
    await api.patch(`/appointments/${id}/`, payload)
    setMessage("Диагноз сохранён")
    await loadAll()
  }

  const canDiagnose = Boolean(user?.is_doctor || user?.is_staff)

  if (authLoading) {
    return <Page title="Приёмы" subtitle="Загрузка..." />
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (!user.is_staff && !user.is_doctor && !user.is_patient) {
    return <Navigate to="/profile" replace />
  }

  const title = user.is_staff || user.is_doctor ? "Приёмы" : "Мои приёмы и оплата"

  return (
    <Page
      title={user.is_doctor && !user.is_staff ? "Мои приёмы" : title}
      subtitle={
        user.is_patient
          ? "Здесь ваши визиты. Неоплаченные можно оплатить."
          : "Фиксация приёма: диагноз, состояние, услуга из прайса."
      }
    >
      <Box
        sx={{
          display: "grid",
          gap: 2,
          gridTemplateColumns: { xs: "1fr", md: canManage || canBook ? "1.4fr 1fr" : "1fr" },
        }}
      >
        <Stack spacing={2}>
          {appointments.map((item) => (
            <AppointmentCard
              key={item.id}
              appointment={item}
              onPay={canPay ? handlePay : null}
              onDiagnose={canDiagnose ? handleDiagnose : null}
            />
          ))}
          {appointments.length === 0 && (
            <Typography color="text.secondary">Приёмов пока нет.</Typography>
          )}
          {error && !canManage && <Alert severity="error">{error}</Alert>}
        </Stack>

        {(canManage || canBook) && (
          <Stack component="form" spacing={2} onSubmit={handleCreate}>
            <Typography variant="h6">{canBook ? "Записаться на приём" : "Новый приём"}</Typography>

            {canManage && (
              <TextField select label="Пациент" value={form.patient} onChange={(event) => setField("patient", event.target.value)}>
                {patients.map((item) => (
                  <MenuItem key={item.id} value={String(item.id)}>{item.full_name}</MenuItem>
                ))}
              </TextField>
            )}

            {(user.is_staff || canBook) && (
              <TextField select label="Врач" value={form.doctor} onChange={(event) => setField("doctor", event.target.value)}>
                {doctors.map((item) => (
                  <MenuItem key={item.id} value={String(item.id)}>
                    {item.full_name} ({item.specialty})
                  </MenuItem>
                ))}
              </TextField>
            )}

            <TextField select label="Услуга" value={form.service} onChange={(event) => setField("service", event.target.value)}>
              {services.map((item) => (
                <MenuItem key={item.id} value={String(item.id)}>
                  {item.name} — {item.price} ₽
                </MenuItem>
              ))}
            </TextField>

            {canManage && (
              <TextField select label="Кабинет" value={form.cabinet} onChange={(event) => setField("cabinet", event.target.value)}>
                <MenuItem value="">Не указан</MenuItem>
                {cabinets.map((item) => (
                  <MenuItem key={item.id} value={String(item.id)}>{item.number}</MenuItem>
                ))}
              </TextField>
            )}

            <TextField
              label="Дата и время"
              type="datetime-local"
              value={form.visited_at}
              required
              onChange={(event) => setField("visited_at", event.target.value)}
              slotProps={{ inputLabel: { shrink: true } }}
            />

            {canManage && (
              <>
                <TextField label="Диагноз" value={form.diagnosis} required onChange={(event) => setField("diagnosis", event.target.value)} />
                <TextField label="Состояние" value={form.condition} required multiline minRows={2} onChange={(event) => setField("condition", event.target.value)} />
                <TextField label="Рекомендации" value={form.recommendations} multiline minRows={2} onChange={(event) => setField("recommendations", event.target.value)} />
              </>
            )}

            <Button type="submit" variant="contained">{canBook ? "Записаться" : "Создать приём"}</Button>
            {message && <Alert severity="success">{message}</Alert>}
            {error && <Alert severity="error">{error}</Alert>}
          </Stack>
        )}
      </Box>
    </Page>
  )
}

export default AppointmentsPage
