import { useState } from 'react'

export default function Hello() {
  const [count, setCount] = useState(0)
  return (
    <section className="panel">
      <h1>Привет, это мой первый компонент на React!</h1>
      <p>Состояние компонента меняется после нажатия кнопки.</p>
      <p aria-live="polite">Количество нажатий: {count}</p>
      <button onClick={() => setCount(count + 1)}>Увеличить счётчик</button>
    </section>
  )
}
