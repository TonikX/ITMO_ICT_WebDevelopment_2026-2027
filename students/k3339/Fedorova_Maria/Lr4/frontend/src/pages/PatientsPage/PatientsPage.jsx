import { useEffect, useState } from "react"
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from "@mui/material"
import { Navigate } from "react-router-dom"

import api from "../../api"
import Page from "../../components/Page/Page"
import { useAuth } from "../../context/AuthContext/AuthContext"

const emptyForm = {
  last_name: "",
  first_name: "",
  middle_name: "",
  birth_date: "",
  gender: "F",
  phone: "",
  address: "",
  passport: "",
  card_number: "",
}

function PatientsPage() {
  const { user, loading: authLoading } = useAuth()
  const [patients, setPatients] = useState([])
  const [search, setSearch] = useState("")
  const [form, setForm] = useState(emptyForm)
  const [message, setMessage] = useState("")
  const [error, setError] = useState("")

  async function loadPatients() {
    const response = await api.get("/patients/", {
      params: { search: search.trim() || undefined },
    })
    setPatients(response.data.results ?? response.data)
  }

  useEffect(() => {
    if (user?.is_staff || user?.is_doctor) {
      loadPatients().catch(() => setError("Не удалось загрузить пациентов"))
    }
  }, [user])

  async function handleCreate(event) {
    event.preventDefault()
    setMessage("")
    setError("")

    try {
      await api.post("/patients/", form)
      setForm(emptyForm)
      setMessage("Пациент добавлен")
      await loadPatients()
    } catch {
      setError("Проверьте поля формы")
    }
  }

  if (authLoading) {
    return <Page title="Пациенты" subtitle="Загрузка..." />
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (!user.is_staff && !user.is_doctor) {
    return <Navigate to="/" replace />
  }

  return (
    <Page
      title={user.is_staff ? "Пациенты" : "Мои пациенты"}
      subtitle={
        user.is_staff
          ? "Все медицинские карты клиники."
          : "Пациенты, которые были у вас на приёме."
      }
    >
      <Stack
        component="form"
        direction={{ xs: "column", sm: "row" }}
        spacing={2}
        sx={{ mb: 3, alignItems: "center" }}
        onSubmit={(event) => {
          event.preventDefault()
          loadPatients().catch(() => setError("Ошибка поиска"))
        }}
      >
        <TextField
          label="Поиск"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="ФИО, телефон, карта"
          fullWidth
        />
        <Button type="submit" variant="contained" sx={{ flexShrink: 0, px: 3 }}>
          Найти
        </Button>
      </Stack>

      <Box
        sx={{
          display: "grid",
          gap: 2,
          gridTemplateColumns: { xs: "1fr", md: user.is_staff ? "1.4fr 1fr" : "1fr" },
        }}
      >
        <Stack spacing={2}>
          {patients.map((patient) => (
            <Card key={patient.id}>
              <CardContent>
                <Typography variant="h6">{patient.full_name}</Typography>
                <Typography color="text.secondary">
                  Карта {patient.card_number} · {patient.phone}
                </Typography>
                <Typography variant="body2">
                  Дата рождения: {patient.birth_date} · {patient.address}
                </Typography>
              </CardContent>
            </Card>
          ))}
          {patients.length === 0 && (
            <Typography color="text.secondary">Пациентов нет.</Typography>
          )}
        </Stack>

        {user.is_staff && (
          <Stack component="form" spacing={2} onSubmit={handleCreate}>
            <Typography variant="h6">Новый пациент</Typography>
            {[
              ["last_name", "Фамилия"],
              ["first_name", "Имя"],
              ["middle_name", "Отчество"],
              ["birth_date", "Дата рождения", "date"],
              ["phone", "Телефон"],
              ["address", "Адрес"],
              ["passport", "Паспорт"],
              ["card_number", "Номер карты"],
            ].map(([name, label, type = "text"]) => (
              <TextField
                key={name}
                label={label}
                type={type}
                value={form[name]}
                required={name !== "middle_name"}
                onChange={(event) =>
                  setForm((prev) => ({ ...prev, [name]: event.target.value }))
                }
                slotProps={type === "date" ? { inputLabel: { shrink: true } } : undefined}
              />
            ))}
            <TextField
              select
              label="Пол"
              value={form.gender}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, gender: event.target.value }))
              }
            >
              <MenuItem value="F">Женский</MenuItem>
              <MenuItem value="M">Мужской</MenuItem>
            </TextField>
            <Button type="submit" variant="contained">Добавить</Button>
            {message && <Alert severity="success">{message}</Alert>}
            {error && <Alert severity="error">{error}</Alert>}
          </Stack>
        )}
      </Box>
    </Page>
  )
}

export default PatientsPage
