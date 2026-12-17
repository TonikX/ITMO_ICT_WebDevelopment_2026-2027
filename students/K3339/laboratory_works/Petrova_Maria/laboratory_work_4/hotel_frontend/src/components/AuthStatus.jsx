import { Alert, Button, CircularProgress, Stack, Typography } from '@mui/material'

export default function AuthStatus({ loading, error, onRetry }) {
  if (loading) return <Stack role="status" direction="row" sx={{ gap: 2, alignItems: 'center', py: 3 }}><CircularProgress size={26} /><Typography>Проверяем вход…</Typography></Stack>
  return <Stack spacing={2}><Alert severity="error">{error}</Alert><Button onClick={onRetry} variant="outlined" sx={{ alignSelf: 'flex-start' }}>Повторить проверку</Button></Stack>
}
