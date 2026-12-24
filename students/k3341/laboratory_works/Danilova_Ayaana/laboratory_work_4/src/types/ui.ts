export interface Option {
  title: string
  value: string
  props?: { disabled: boolean; 'aria-disabled'?: boolean }
}

export interface Column<T> {
  title: string
  value(row: T): string | number
}
