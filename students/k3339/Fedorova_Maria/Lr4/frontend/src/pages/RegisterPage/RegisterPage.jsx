import { useState } from "react"
import { Box, Button, Paper, Stack, TextField, Typography } from "@mui/material"
import { useNavigate } from "react-router-dom"

import api from "../../api"

function RegisterPage() {
  const [username, setUsername] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [errors, setErrors] = useState({
    username: "",
    email: "",
    password: "",
  })

  const navigate = useNavigate()

  async function handleSubmit(event) {
    event.preventDefault()

    const nextErrors = {
      username: username.trim() ? "" : "Обязательное поле",
      email: email.trim() ? "" : "Обязательное поле",
      password: password ? "" : "Обязательное поле",
    }

    setErrors(nextErrors)

    if (nextErrors.username || nextErrors.email || nextErrors.password) {
      return
    }

    try {
      await api.post("/auth/users/", {
        username,
        email,
        password,
      })
      navigate("/login")
    } catch (error) {
      const data = error.response?.data || {}
      setErrors({
        username: data.username?.[0] || data.non_field_errors?.[0] || "",
        email: data.email?.[0] || "",
        password: data.password?.[0] || "Не удалось зарегистрироваться",
      })
    }
  }

  return (
    <Box sx={{ display: "grid", placeItems: "center", minHeight: "70vh", px: 2 }}>
      <Paper sx={{ p: 4, width: "100%", maxWidth: 420 }}>
        <Typography variant="h5" component="h1" sx={{ mb: 2 }}>
          Регистрация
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
            label="Email"
            type="email"
            value={email}
            error={Boolean(errors.email)}
            helperText={errors.email}
            onChange={(event) => {
              setEmail(event.target.value)
              setErrors((prev) => ({ ...prev, email: "" }))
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
          <Button type="submit" variant="contained">
            Зарегистрироваться
          </Button>
        </Stack>
      </Paper>
    </Box>
  )
}

export default RegisterPage
