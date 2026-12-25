export const statuses = [
  { title: 'В планах', value: 'planned' },
  { title: 'В процессе', value: 'playing' },
  { title: 'Пройдена', value: 'completed' },
  { title: 'Заброшена', value: 'dropped' },
]

export function statusLabel(value) {
  return statuses.find(x => x.value === value)?.title || value
}

export function filterGames(games, links, releases, { query = '', genre = null, platform = null }) {
  const term = (query || '').trim().toLocaleLowerCase()
  return games.filter(game =>
    (!term || game.title.toLocaleLowerCase().includes(term)) &&
    (genre == null || links.some(link => link.game === game.id && link.genre === genre)) &&
    (platform == null || releases.some(release => release.game === game.id && release.platform === platform))
  )
}

export function entryPayload(form) {
  const minutes = Number(form.minutes)
  const rating = form.rating === '' || form.rating == null ? null : Number(form.rating)
  if (form.minutes === '' || form.minutes == null || !Number.isInteger(minutes) || minutes < 0)
    throw Error('Введите неотрицательное целое количество минут.')
  if (rating != null && (!Number.isInteger(rating) || rating < 1 || rating > 10))
    throw Error('Оценка должна быть целым числом от 1 до 10.')
  if (form.status === 'completed' && (!form.completed_on || form.completed_on < form.added_on))
    throw Error('Укажите дату завершения не раньше даты добавления.')
  return {
    status: form.status, minutes, rating,
    completed_on: form.status === 'completed' ? form.completed_on : null,
  }
}
