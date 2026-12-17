import { Box, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material'

export default function RoomList({ rooms }) {
  return (
    <TableContainer component={Paper} variant="outlined">
      <Table aria-label="Номера гостиницы" sx={{ minWidth: 800 }}>
        <TableHead><TableRow>{['Номер', 'Этаж', 'Тип номера', 'Вместимость', 'Стоимость за ночь', 'Статус'].map(label => <TableCell key={label}>{label}</TableCell>)}</TableRow></TableHead>
        <TableBody>{rooms.map(room => <TableRow key={room.id} hover>
          <TableCell sx={{ fontWeight: 700 }}>{room.number}</TableCell><TableCell>{room.floor_number}</TableCell><TableCell>{room.room_type_name}</TableCell>
          <TableCell>{room.capacity}</TableCell><TableCell>{Number(room.price_per_night).toLocaleString('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 2 })}</TableCell>
          <TableCell><Box sx={{ display: 'flex', alignItems: 'center', gap: 1, whiteSpace: 'nowrap', fontSize: 14 }}><Box component="span" aria-hidden="true" sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: room.is_occupied ? 'warning.main' : 'success.main' }} />{room.is_occupied ? 'Занят' : 'Свободен'}</Box></TableCell>
        </TableRow>)}</TableBody>
      </Table>
    </TableContainer>
  )
}
