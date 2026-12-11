import { Link, Navigate, Route, Routes } from "react-router-dom"

import Hello from "./components/Hello"
import WarriorsPage from "./pages/WarriorsPage"

function App() {
  return (
    <div style={{ fontFamily: "sans-serif", padding: 24 }}>
      <nav style={{ display: "flex", gap: 16, marginBottom: 24 }}>
        <Link to="/hi">Первый компонент</Link>
        <Link to="/warriors">Воины</Link>
      </nav>
      <Routes>
        <Route path="/" element={<Navigate to="/hi" replace />} />
        <Route path="/hi" element={<Hello />} />
        <Route path="/warriors" element={<WarriorsPage />} />
      </Routes>
    </div>
  )
}

export default App
