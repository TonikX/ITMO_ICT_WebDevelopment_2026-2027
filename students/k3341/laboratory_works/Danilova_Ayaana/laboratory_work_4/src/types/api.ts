export type UUID = string
export type EmployeeRole = 'manager' | 'editor'
export type ContractStatus = 'draft' | 'signed' | 'cancelled'
export type OrderStatus = 'new' | 'paid' | 'completed' | 'cancelled'
export type TransactionType = 'income' | 'expense'

export interface UserProfile {
  id: number
  username: string
  email: string
  first_name?: string
  last_name?: string
}
export type ProfileFields = Partial<Omit<UserProfile, 'id'>>
export interface Credentials {
  username: string
  password: string
}

export interface Author {
  id: UUID
  first_name: string
  last_name: string
  email: string
}
export interface Employee extends Author {
  role: EmployeeRole
}
export interface Contract {
  id: UUID
  manager: UUID
  number: string
  signed_on: string | null
  royalty: string
  status: ContractStatus
}
export interface BookAuthor {
  author: UUID
  position: number
  royalty_share: string
  contract_signed: boolean
}
export interface BookEditor {
  editor: UUID
  is_responsible: boolean
}
export interface Book {
  id: UUID
  contract: UUID
  isbn: string
  title: string
  pages: number
  illustrated: boolean
  price: string
  published_on: string | null
  authors: BookAuthor[]
  editors: BookEditor[]
}
export interface Customer {
  id: UUID
  name: string
  email: string
  phone: string
}
export interface OrderItem {
  book: UUID
  quantity: number
  purchase_price: string
}
export interface Order {
  id: UUID
  customer: UUID
  number: string
  ordered_on: string
  status: OrderStatus
  items: OrderItem[]
}
export interface FinancialTransaction {
  id: UUID
  contract: UUID | null
  order: UUID | null
  transacted_on: string
  type: TransactionType
  amount: string
  description: string
}

export interface ResponsibleEditor {
  id: UUID
  title: string
  book_editors__editor_id: UUID
  book_editors__editor__first_name: string
  book_editors__editor__last_name: string
}
export interface EditorCount {
  id: UUID
  title: string
  editor_count: number
}
export interface MonthlyCount {
  month: number
  count: number
}
export interface ManagerRank {
  manager_id: UUID
  manager__first_name: string
  manager__last_name: string
  contract_count: number
}
export interface QuarterlyTotal {
  month: number
  contract_count: number
  total_royalty: string
  total_pages: number
  illustrated_books: number
}
export interface QuarterlyBook extends Omit<Book, 'authors' | 'editors'> {
  authors: (BookAuthor & { name: string })[]
  editors: (BookEditor & { name: string })[]
}
export interface QuarterlyReport {
  year: number
  quarter: number
  contracts: { contract: Contract; book: QuarterlyBook | null }[]
  monthly_totals: QuarterlyTotal[]
}
export interface ApiError {
  status?: number
  message: string
  fields: Record<string, string[]>
}
