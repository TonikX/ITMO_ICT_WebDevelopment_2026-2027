import { useState } from "react"
import { Box, Button, Card, CardContent, Chip, Stack, TextField, Typography } from "@mui/material"

function AppointmentCard({ appointment, onPay, onDiagnose }) {
  const isBooking = !appointment.diagnosis
  const [open, setOpen] = useState(false)
  const [diagnosis, setDiagnosis] = useState("")
  const [condition, setCondition] = useState("")
  const [recommendations, setRecommendations] = useState("")
  const [saving, setSaving] = useState(false)

  async function handleSave(event) {
    event.preventDefault()
    if (!onDiagnose) {
      return
    }
    setSaving(true)
    try {
      await onDiagnose(appointment.id, {
        diagnosis,
        condition,
        recommendations,
      })
      setOpen(false)
    } finally {
      setSaving(false)
    }
  }

  return (
    <Card>
      <CardContent>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={2} sx={{ justifyContent: "space-between" }}>
          <Box>
            <Typography variant="h6">{appointment.patient_name}</Typography>
            <Typography color="text.secondary">
              {appointment.doctor_name} · {appointment.doctor_specialty}
            </Typography>
            <Typography variant="body2" sx={{ mt: 1 }}>
              {new Date(appointment.visited_at).toLocaleString("ru-RU")} · {appointment.service_name} · {appointment.cost} ₽
            </Typography>
            <Typography variant="body2" sx={{ mt: 1 }}>
              {isBooking
                ? "Статус: запись на приём (ожидает осмотра)"
                : `Диагноз: ${appointment.diagnosis}`}
            </Typography>
            {!isBooking && appointment.condition && (
              <Typography variant="body2">Состояние: {appointment.condition}</Typography>
            )}

            {isBooking && onDiagnose && open && (
              <Stack component="form" spacing={1.5} onSubmit={handleSave} sx={{ mt: 2 }}>
                <TextField label="Диагноз" value={diagnosis} onChange={(event) => setDiagnosis(event.target.value)} required />
                <TextField label="Состояние" value={condition} onChange={(event) => setCondition(event.target.value)} required />
                <TextField label="Рекомендации" value={recommendations} onChange={(event) => setRecommendations(event.target.value)} />
                <Stack direction="row" spacing={1}>
                  <Button type="submit" variant="contained" disabled={saving}>Сохранить осмотр</Button>
                  <Button type="button" onClick={() => setOpen(false)}>Отмена</Button>
                </Stack>
              </Stack>
            )}
          </Box>

          <Stack spacing={1} sx={{ alignItems: { sm: "flex-end" } }}>
            {isBooking && <Chip label="Запись" />}
            <Chip
              label={appointment.is_paid ? "Оплачено" : "Не оплачено"}
              color={appointment.is_paid ? "success" : "warning"}
            />
            {isBooking && onDiagnose && !open && (
              <Button variant="contained" onClick={() => setOpen(true)}>Внести диагноз</Button>
            )}
            {!appointment.is_paid && onPay && (
              <Button variant="contained" onClick={() => onPay(appointment.id)}>Оплатить</Button>
            )}
          </Stack>
        </Stack>
      </CardContent>
    </Card>
  )
}

export default AppointmentCard
