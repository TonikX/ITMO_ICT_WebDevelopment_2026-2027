export function findBusType(types, id) {
  for (const type of types) {
    if (type.bus_type_id === id) {
      return type
    }
  }
  return null
}

export function operationStatus(bus, today) {
  if (bus.arrival_date > today) {
    return { value: 'pending', label: 'Ещё не поступил', color: 'muted' }
  }
  if (bus.write_off_date && bus.write_off_date < today) {
    return { value: 'written-off', label: 'Списан', color: 'muted' }
  }
  return { value: 'operating', label: 'В эксплуатации', color: 'success' }
}
