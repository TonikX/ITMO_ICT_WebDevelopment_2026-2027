import { useEffect, useState } from "react"
import {
  Alert,
  Box,
  Button,
  Card,
  CardActions,
  CardContent,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from "@mui/material"
import { Link } from "react-router-dom"

import api from "../../api"
import Page from "../../components/Page/Page"

function DoctorsPage() {
  const [doctors, setDoctors] = useState([])
  const [search, setSearch] = useState("")
  const [specialty, setSpecialty] = useState("")
  const [ordering, setOrdering] = useState("last_name")
  const [page, setPage] = useState(1)
  const [count, setCount] = useState(0)
  const [next, setNext] = useState(null)
  const [previous, setPrevious] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  async function loadDoctors(pageNumber = page) {
    setLoading(true)
    setError("")

    try {
      const response = await api.get("/doctors/", {
        params: {
          page: pageNumber,
          search: search.trim() || undefined,
          specialty: specialty.trim() || undefined,
          ordering,
        },
      })

      setDoctors(response.data.results)
      setCount(response.data.count)
      setNext(response.data.next)
      setPrevious(response.data.previous)
    } catch {
      setError("Не удалось загрузить врачей")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDoctors()
  }, [page, ordering])

  function handleSearch(event) {
    event.preventDefault()
    if (page !== 1) {
      setPage(1)
      return
    }
    loadDoctors(1)
  }

  function handleReset() {
    setSearch("")
    setSpecialty("")
    setOrdering("last_name")
    if (page !== 1) {
      setPage(1)
      return
    }
    setTimeout(() => loadDoctors(1), 0)
  }

  return (
    <Page
      title="Врачи клиники"
      subtitle="Специалисты, график работы и коммерческий приём пациентов."
    >
      <Stack
        component="form"
        direction={{ xs: "column", md: "row" }}
        spacing={2}
        onSubmit={handleSearch}
        sx={{ mb: 4, alignItems: { md: "center" } }}
      >
        <TextField
          label="Поиск"
          value={search}
          placeholder="ФИО или специальность"
          onChange={(event) => setSearch(event.target.value)}
          fullWidth
        />
        <TextField
          label="Специальность"
          value={specialty}
          placeholder="Терапевт"
          onChange={(event) => setSpecialty(event.target.value)}
          fullWidth
        />
        <TextField
          select
          label="Сортировка"
          value={ordering}
          onChange={(event) => setOrdering(event.target.value)}
          fullWidth
        >
          <MenuItem value="last_name">По фамилии</MenuItem>
          <MenuItem value="specialty">По специальности</MenuItem>
          <MenuItem value="work_start">По дате найма</MenuItem>
        </TextField>
        <Button type="submit" variant="contained" sx={{ px: 3, flexShrink: 0 }}>
          Найти
        </Button>
        <Button type="button" variant="outlined" onClick={handleReset} sx={{ px: 3, flexShrink: 0 }}>
          Сброс
        </Button>
      </Stack>

      {loading && <Typography color="text.secondary">Загрузка...</Typography>}
      {error && <Alert severity="error">{error}</Alert>}

      {!loading && !error && (
        <>
          <Box
            sx={{
              display: "grid",
              gap: 2,
              gridTemplateColumns: { xs: "1fr", md: "1fr 1fr" },
              alignItems: "stretch",
            }}
          >
            {doctors.map((doctor) => (
              <Card key={doctor.id} sx={{ display: "flex", flexDirection: "column" }}>
                <CardContent sx={{ flexGrow: 1, pb: 1 }}>
                  <Typography color="secondary" variant="overline" sx={{ display: "block", mb: 0.5 }}>
                    {doctor.specialty}
                  </Typography>
                  <Typography variant="h6" sx={{ mb: 0.5 }}>{doctor.full_name}</Typography>
                  <Typography color="text.secondary">{doctor.education}</Typography>
                  <Typography variant="body2" sx={{ mt: 1.5 }}>
                    С {doctor.work_start} · Договор {doctor.contract_number}
                  </Typography>
                </CardContent>
                <CardActions disableSpacing sx={{ px: 2, pt: 1, pb: 2, gap: 1.5 }}>
                  <Button component={Link} to={`/doctors/${doctor.id}`} variant="outlined">
                    Подробнее
                  </Button>
                  <Button component={Link} to={`/doctors/${doctor.id}`} variant="contained">
                    Записаться
                  </Button>
                </CardActions>
              </Card>
            ))}
          </Box>

          {doctors.length === 0 && (
            <Typography color="text.secondary" sx={{ mt: 2 }}>
              Врачи не найдены.
            </Typography>
          )}

          <Stack direction="row" spacing={2} sx={{ mt: 3, alignItems: "center" }}>
            <Button disabled={!previous} onClick={() => setPage((value) => value - 1)}>
              Назад
            </Button>
            <Typography>
              {page} / {Math.max(1, Math.ceil(count / 8))}
            </Typography>
            <Button disabled={!next} onClick={() => setPage((value) => value + 1)}>
              Дальше
            </Button>
          </Stack>
        </>
      )}
    </Page>
  )
}

export default DoctorsPage
