import { useEffect, useState } from "react"
import { Alert, Button, Card, CardContent, MenuItem, Stack, TextField, Typography } from "@mui/material"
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

function ProfilePage() {
  const { user, loading: authLoading, loadUser } = useAuth()
  const [card, setCard] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [message, setMessage] = useState("")
  const [error, setError] = useState("")

  useEffect(() => {
    if (!user?.is_patient) {
      return
    }

    api
      .get("/patients/")
      .then((response) => {
        const list = response.data.results ?? response.data
        setCard(list[0] || null)
      })
      .catch(() => setError("Не удалось загрузить медкарту"))
  }, [user])

  async function handleCreate(event) {
    event.preventDefault()
    setMessage("")
    setError("")

    try {
      const response = await api.post("/patients/", form)
      setCard(response.data)
      setMessage("Медкарта создана")
      await loadUser()
    } catch (err) {
      const data = err.response?.data
      setError(
        typeof data === "object"
          ? Object.values(data).flat().join(" ")
          : "Не удалось создать карту",
      )
    }
  }

  if (authLoading) {
    return <Page title="Медицинская карта" subtitle="Загрузка..." />
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (user.is_staff || user.is_doctor) {
    return <Navigate to="/" replace />
  }

  return (
    <Page
      title="Медицинская карта"
      subtitle="Пациент оформляет карту один раз, затем видит свои приёмы и оплачивает их."
    >
      {card ? (
        <Card sx={{ maxWidth: 480 }}>
          <CardContent>
            <Typography variant="h6">{card.full_name}</Typography>
            <Typography>Номер карты: {card.card_number}</Typography>
            <Typography>Телефон: {card.phone}</Typography>
            <Typography>Адрес: {card.address}</Typography>
            <Typography>Дата рождения: {card.birth_date}</Typography>
          </CardContent>
        </Card>
      ) : (
        <Stack component="form" spacing={2} onSubmit={handleCreate} sx={{ maxWidth: 480 }}>
          <Typography variant="h6">Оформить карту</Typography>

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
          <Button type="submit" variant="contained">Сохранить</Button>
          {message && <Alert severity="success">{message}</Alert>}
          {error && <Alert severity="error">{error}</Alert>}
        </Stack>
      )}
    </Page>
  )
}

export default ProfilePage
