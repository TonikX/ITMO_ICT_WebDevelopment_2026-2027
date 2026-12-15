import axios from 'axios'

// API воинов из практики 3.2 (laboratory_work_3/practice_3_2)
export const api = axios.create({
  baseURL: 'http://localhost:8000/api',
})

export const RACES = [
  { value: 'h', title: 'Human' },
  { value: 'a', title: 'Asgardian' },
  { value: 'm', title: 'Mutated Human' },
  { value: 's', title: 'Synthetic' },
  { value: 'k', title: 'Kree-Human Hybrid' },
]
