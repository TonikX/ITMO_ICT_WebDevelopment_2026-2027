function WarriorList({ warriors }) {
  return (
    <div>
      {warriors.map((warrior) => (
        <div key={warrior.id} style={{ marginBottom: 12 }}>
          <div><strong>Имя:</strong> {warrior.name}</div>
          <div><strong>Раса:</strong> {warrior.race}</div>
          <div><strong>Уровень:</strong> {warrior.level}</div>
        </div>
      ))}
    </div>
  )
}

export default WarriorList
