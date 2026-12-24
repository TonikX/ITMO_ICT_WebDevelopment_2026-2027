import assert from 'node:assert/strict'

function summarize(rooms) {
  const free = rooms.filter((room) => !room.occupied)
  const rates = free.map((room) => room.rate)
  return { numbers: free.map((room) => room.number), total: rates.reduce((a, b) => a + b, 0) }
}
const rooms = [
  { number: 101, rate: 3200, occupied: true },
  { number: 102, rate: 4300, occupied: false },
  { number: 201, rate: 3200, occupied: false },
]
assert.deepEqual(summarize(rooms), { numbers: [102, 201], total: 7500 })
assert.deepEqual(summarize([]), { numbers: [], total: 0 })
console.log(summarize(rooms))
