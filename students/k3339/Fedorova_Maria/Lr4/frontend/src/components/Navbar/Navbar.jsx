import { AppBar, Box, Button, Toolbar, Typography } from "@mui/material"
import { Link, useNavigate } from "react-router-dom"

import { useAuth } from "../../context/AuthContext/AuthContext"

function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate("/login")
  }

  const roleLabel = {
    admin: "админ",
    doctor: "врач",
    patient: "пациент",
    guest: "гость",
  }[user?.role || "guest"]

  return (
    <AppBar position="sticky" color="primary" elevation={0}>
      <Toolbar sx={{ gap: 1, flexWrap: "wrap" }}>
        <Typography
          component={Link}
          to="/"
          variant="h6"
          sx={{ color: "inherit", textDecoration: "none", mr: 2 }}
        >
          Clinic
        </Typography>

        <Button color="inherit" component={Link} to="/">
          Врачи
        </Button>

        {user?.is_staff && (
          <>
            <Button color="inherit" component={Link} to="/patients">
              Пациенты
            </Button>
            <Button color="inherit" component={Link} to="/appointments">
              Приёмы
            </Button>
            <Button color="inherit" component={Link} to="/analytics">
              Аналитика
            </Button>
          </>
        )}

        {user?.is_doctor && !user?.is_staff && (
          <>
            <Button color="inherit" component={Link} to="/patients">
              Мои пациенты
            </Button>
            <Button color="inherit" component={Link} to="/appointments">
              Мои приёмы
            </Button>
          </>
        )}

        {user?.is_patient && !user?.is_staff && !user?.is_doctor && (
          <>
            <Button color="inherit" component={Link} to="/appointments">
              Мои приёмы
            </Button>
            <Button color="inherit" component={Link} to="/profile">
              Медкарта
            </Button>
          </>
        )}

        {user && !user.is_staff && !user.is_doctor && !user.is_patient && (
          <Button color="inherit" component={Link} to="/profile">
            Оформить медкарту
          </Button>
        )}

        <Box sx={{ flexGrow: 1 }} />

        {!user ? (
          <>
            <Button color="inherit" component={Link} to="/login">
              Войти
            </Button>
            <Button color="secondary" variant="contained" component={Link} to="/register">
              Регистрация
            </Button>
          </>
        ) : (
          <>
            <Typography variant="body2" sx={{ mr: 1 }}>
              {user.username} · {roleLabel}
            </Typography>
            <Button color="inherit" component={Link} to="/account">
              Учётные данные
            </Button>
            <Button color="inherit" onClick={handleLogout}>
              Выйти
            </Button>
          </>
        )}
      </Toolbar>
    </AppBar>
  )
}

export default Navbar
