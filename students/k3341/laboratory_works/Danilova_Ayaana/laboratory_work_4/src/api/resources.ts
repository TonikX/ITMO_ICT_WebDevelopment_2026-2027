import { http } from './http'
import type {
  Author,
  Book,
  Contract,
  Customer,
  Employee,
  FinancialTransaction,
  Order,
  UUID,
} from '@/types/api'

export type Filters = Record<string, string | boolean>
type ResourceRecord = { id: UUID }

export interface Resource<T extends ResourceRecord> {
  list(filters?: Filters): Promise<T[]>
  create(data: Omit<T, 'id'>): Promise<T>
  update(id: UUID, data: Omit<T, 'id'>): Promise<T>
  remove(id: UUID): Promise<void>
}

function resource<T extends ResourceRecord>(path: string): Resource<T> {
  const url = '/' + path + '/'
  return {
    async list(filters?: Filters): Promise<T[]> {
      return (await http.get<T[]>(url, { params: filters })).data
    },
    async create(data: Omit<T, 'id'>): Promise<T> {
      return (await http.post<T>(url, data)).data
    },
    async update(id: UUID, data: Omit<T, 'id'>): Promise<T> {
      return (await http.put<T>(url + id + '/', data)).data
    },
    async remove(id: UUID): Promise<void> {
      await http.delete(url + id + '/')
    },
  }
}

export const authors = resource<Author>('authors')
export const employees = resource<Employee>('employees')
export const contracts = resource<Contract>('contracts')
export const books = resource<Book>('books')
export const customers = resource<Customer>('customers')
export const orders = resource<Order>('orders')
export const transactions = resource<FinancialTransaction>('financial-transactions')
