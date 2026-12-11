import { useEffect, useState } from "react"
import axios from "axios"

import WarriorForm from "../components/WarriorForm"
import WarriorList from "../components/WarriorList"

const api = axios.create({ baseURL: "http://127.0.0.1:8001/api" })

function WarriorsPage() {
  const [warriors, setWarriors] = useState([])
  const [error, setError] = useState("")

  async function fetchWarriors() {
    setError("")
    try {
      const response = await api.get("/warriors/")
      const data = response.data
      setWarriors(data.results ?? data)
    } catch {
      setError("Не удалось получить список воинов. Проверьте backend и CORS.")
    }
  }

  useEffect(() => {
    fetchWarriors()
  }, [])

  return (
    <div>
      <h1>Портал информации о воинах в онлайн-РПГ</h1>
      <button type="button" onClick={fetchWarriors}>Получить список воинов</button>
      {error && <p role="alert">{error}</p>}
      <WarriorForm onCreated={fetchWarriors} />
      <WarriorList warriors={warriors} />
    </div>
  )
}

export default WarriorsPage
