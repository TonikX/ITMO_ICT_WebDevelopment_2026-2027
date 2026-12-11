import { useState } from "react"
import axios from "axios"

const api = axios.create({ baseURL: "http://127.0.0.1:8001/api" })

function WarriorForm({ onCreated }) {
  const [warrior, setWarrior] = useState({ name: "", race: "", level: 1 })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")

  async function createWarrior(event) {
    event.preventDefault()
    if (saving) {
      return
    }
    setSaving(true)
    setError("")
    try {
      await api.post("/warriors/", {
        name: warrior.name,
        race: warrior.race,
        level: Number(warrior.level),
      })
      setWarrior({ name: "", race: "", level: 1 })
      onCreated()
    } catch (err) {
      setError(
        err.response
          ? `Ошибка ${err.response.status}: ${JSON.stringify(err.response.data)}`
          : "Сервер недоступен. Проверьте backend и CORS.",
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={createWarrior}>
      <h2>Создание воина</h2>
      <label>
        Имя
        <input
          value={warrior.name}
          required
          maxLength={100}
          onChange={(event) => setWarrior((prev) => ({ ...prev, name: event.target.value }))}
        />
      </label>
      <label>
        Раса
        <select
          value={warrior.race}
          required
          onChange={(event) => setWarrior((prev) => ({ ...prev, race: event.target.value }))}
        >
          <option value="">Выберите расу</option>
          <option value="student">student</option>
          <option value="developer">developer</option>
          <option value="teamlead">teamlead</option>
        </select>
      </label>
      <label>
        Уровень
        <input
          type="number"
          min={1}
          value={warrior.level}
          required
          onChange={(event) => setWarrior((prev) => ({ ...prev, level: event.target.value }))}
        />
      </label>
      <button type="submit" disabled={saving}>Создать</button>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}

export default WarriorForm
