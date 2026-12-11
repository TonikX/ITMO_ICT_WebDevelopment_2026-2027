import { useState } from "react"
import { Alert, Button, Paper, Stack, TextField, Typography } from "@mui/material"
import { Navigate } from "react-router-dom"

import api from "../../api"
import Page from "../../components/Page/Page"
import { useAuth } from "../../context/AuthContext/AuthContext"

function AccountPage() {
  const { user, loading, loadUser } = useAuth()
  const [usernameForm, setUsernameForm] = useState({
    new_username: "",
    current_password: "",
  })
  const [passwordForm, setPasswordForm] = useState({
    current_password: "",
    new_password: "",
  })
  const [usernameMessage, setUsernameMessage] = useState("")
  const [passwordMessage, setPasswordMessage] = useState("")
  const [usernameError, setUsernameError] = useState("")
  const [passwordError, setPasswordError] = useState("")

  async function handleUsername(event) {
    event.preventDefault()
    setUsernameMessage("")
    setUsernameError("")

    try {
      await api.post("/auth/users/set_username/", usernameForm)
      setUsernameMessage("Логин изменён")
      setUsernameForm({ new_username: "", current_password: "" })
      await loadUser()
    } catch (error) {
      const data = error.response?.data
      setUsernameError(
        data
          ? Object.values(data).flat().join(" ")
          : "Не удалось сменить логин",
      )
    }
  }

  async function handlePassword(event) {
    event.preventDefault()
    setPasswordMessage("")
    setPasswordError("")

    try {
      await api.post("/auth/users/set_password/", passwordForm)
      setPasswordMessage("Пароль изменён")
      setPasswordForm({ current_password: "", new_password: "" })
    } catch (error) {
      const data = error.response?.data
      setPasswordError(
        data
          ? Object.values(data).flat().join(" ")
          : "Не удалось сменить пароль",
      )
    }
  }

  if (loading) {
    return <Page title="Учётные данные" subtitle="Загрузка..." />
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  return (
    <Page
      title="Учётные данные"
      subtitle="Смена логина и пароля через Djoser."
    >
      <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
        <Paper sx={{ p: 3, flex: 1 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            Новый логин
          </Typography>
          <Stack component="form" spacing={2} onSubmit={handleUsername}>
            <TextField
              label="Новый логин"
              value={usernameForm.new_username}
              onChange={(event) =>
                setUsernameForm((prev) => ({
                  ...prev,
                  new_username: event.target.value,
                }))
              }
              required
            />
            <TextField
              label="Текущий пароль"
              type="password"
              value={usernameForm.current_password}
              onChange={(event) =>
                setUsernameForm((prev) => ({
                  ...prev,
                  current_password: event.target.value,
                }))
              }
              required
            />
            <Button type="submit" variant="contained">
              Сменить логин
            </Button>
            {usernameMessage && <Alert severity="success">{usernameMessage}</Alert>}
            {usernameError && <Alert severity="error">{usernameError}</Alert>}
          </Stack>
        </Paper>

        <Paper sx={{ p: 3, flex: 1 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            Новый пароль
          </Typography>
          <Stack component="form" spacing={2} onSubmit={handlePassword}>
            <TextField
              label="Текущий пароль"
              type="password"
              value={passwordForm.current_password}
              onChange={(event) =>
                setPasswordForm((prev) => ({
                  ...prev,
                  current_password: event.target.value,
                }))
              }
              required
            />
            <TextField
              label="Новый пароль"
              type="password"
              value={passwordForm.new_password}
              onChange={(event) =>
                setPasswordForm((prev) => ({
                  ...prev,
                  new_password: event.target.value,
                }))
              }
              required
            />
            <Button type="submit" variant="contained">
              Сменить пароль
            </Button>
            {passwordMessage && <Alert severity="success">{passwordMessage}</Alert>}
            {passwordError && <Alert severity="error">{passwordError}</Alert>}
          </Stack>
        </Paper>
      </Stack>
    </Page>
  )
}

export default AccountPage
