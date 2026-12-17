import api from './http'

// Поля соответствуют AnimalSerializer в Django REST Framework.
export interface Animal {
  id_animal: number
  name: string
  birth_date: string
  gender: 'M' | 'F'
  care_notes: string | null
  habitat_zone: number
  species: number
}

type PaginatedResponse<T> = {
  results: T[]
}

export const animalsApi = {
  async list(): Promise<Animal[]> {
    const { data } = await api.get<Animal[] | PaginatedResponse<Animal>>('/api/animals/')
    return Array.isArray(data) ? data : data.results
  },
}
