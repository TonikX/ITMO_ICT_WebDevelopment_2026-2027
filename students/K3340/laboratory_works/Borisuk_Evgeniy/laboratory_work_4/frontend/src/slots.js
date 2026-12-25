export function availableEnds(slots, start, now = Date.now()) {
  const index = slots.findIndex((slot) => slot.starts_at === start);
  if (index < 0 || Date.parse(start) <= now) return [];
  const result = [];
  for (let i = index; i < slots.length && i < index + 8; i++) {
    if (
      i > index &&
      Date.parse(slots[i - 1].ends_at) !== Date.parse(slots[i].starts_at)
    )
      break;
    result.push(slots[i].ends_at);
  }
  return result;
}
