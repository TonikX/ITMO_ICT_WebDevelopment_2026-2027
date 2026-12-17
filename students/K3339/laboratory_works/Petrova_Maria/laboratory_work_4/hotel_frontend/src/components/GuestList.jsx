import { useState } from 'react'
import { Button, Dialog, DialogActions, DialogContent, DialogTitle, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from '@mui/material'

export default function GuestList({ guests }) {
  const [selected, setSelected] = useState(null)
  return <>
    <TableContainer component={Paper} variant="outlined"><Table aria-label="Гости гостиницы" sx={{ minWidth: 640 }}>
      <TableHead><TableRow><TableCell>ФИО</TableCell><TableCell>Город прибытия</TableCell><TableCell>Действия</TableCell></TableRow></TableHead>
      <TableBody>{guests.map(guest => <TableRow key={guest.id} hover><TableCell>{guest.last_name} {guest.first_name} {guest.middle_name}</TableCell><TableCell>{guest.arrival_city}</TableCell><TableCell><Button size="small" onClick={() => setSelected(guest)} aria-label={`Сведения о госте ${guest.last_name} ${guest.first_name}`}>Сведения</Button></TableCell></TableRow>)}</TableBody>
    </Table></TableContainer>
    <Dialog open={Boolean(selected)} onClose={() => setSelected(null)} fullWidth maxWidth="xs">
      <DialogTitle>Сведения о госте</DialogTitle><DialogContent>{selected && <><Typography gutterBottom sx={{ overflowWrap: 'anywhere' }}>{selected.last_name} {selected.first_name} {selected.middle_name}</Typography><Typography color="text.secondary">Город прибытия: {selected.arrival_city}</Typography><Typography>Паспорт: {selected.passport_series} {selected.passport_number}</Typography><Typography>Гость №{selected.id}</Typography></>}</DialogContent>
      <DialogActions><Button onClick={() => setSelected(null)}>Закрыть</Button></DialogActions>
    </Dialog>
  </>
}
