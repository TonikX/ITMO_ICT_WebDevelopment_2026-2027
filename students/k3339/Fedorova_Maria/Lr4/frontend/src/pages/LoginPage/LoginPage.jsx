import { useState } from "react"
import { Alert, Box, Button, Paper, Stack, TextField, Typography } from "@mui/material"
import { useNavigate } from "react-router-dom"

import { useAuth } from "../../context/AuthContext/AuthContext"

function LoginPage() {
  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")
  const [errors, setErrors] = useState({
    username: "",
    password: "",
  })

  const navigate = useNavigate()
  const { login } = useAuth()

  async function handleSubmit(event) {
    event.preventDefault()

    const nextErrors = {
      username: username.trim() ? "" : "Обязательное поле",
      password: password ? "" : "Обязательное поле",
    }

    setErrors(nextErrors)

    if (nextErrors.username || nextErrors.password) {
      return
    }

    try {
      await login(username, password)
      navigate("/")
    } catch {
      setErrors({
        username: "Неверный логин или пароль",
        password: "",
      })
    }
  }

  return (
    <Box sx={{ display: "grid", placeItems: "center", minHeight: "70vh", px: 2 }}>
      <Paper sx={{ p: 4, width: "100%", maxWidth: 420 }}>
        <Typography variant="h5" component="h1" sx={{ mb: 2 }}>
          Вход
        </Typography>

        <Stack component="form" spacing={2} onSubmit={handleSubmit} noValidate>
          <TextField
            label="Логин"
            value={username}
            error={Boolean(errors.username)}
            helperText={errors.username}
            onChange={(event) => {
              setUsername(event.target.value)
              setErrors((prev) => ({ ...prev, username: "" }))
            }}
          />
          <TextField
            label="Пароль"
            type="password"
            value={password}
            error={Boolean(errors.password)}
            helperText={errors.password}
            onChange={(event) => {
              setPassword(event.target.value)
              setErrors((prev) => ({ ...prev, password: "" }))
            }}
          />
          {errors.username === "Неверный логин или пароль" && (
            <Alert severity="error">{errors.username}</Alert>
          )}
          <Button type="submit" variant="contained">
            Войти
          </Button>
        </Stack>
      </Paper>
    </Box>
  )
}

export default LoginPage
