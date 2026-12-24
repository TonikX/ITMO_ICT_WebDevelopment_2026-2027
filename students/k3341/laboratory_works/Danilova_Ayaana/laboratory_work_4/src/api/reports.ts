import { http } from './http'
import type {
  Book,
  EditorCount,
  ManagerRank,
  MonthlyCount,
  QuarterlyReport,
  ResponsibleEditor,
  UUID,
} from '@/types/api'

export async function booksByAuthor(authorId: UUID): Promise<Book[]> {
  return (await http.get<Book[]>('/reports/books-by-author/' + encodeURIComponent(authorId) + '/'))
    .data
}
export async function responsibleEditors(): Promise<ResponsibleEditor[]> {
  return (await http.get<ResponsibleEditor[]>('/reports/responsible-editors/')).data
}
export async function editorCounts(): Promise<EditorCount[]> {
  return (await http.get<EditorCount[]>('/reports/editor-counts/')).data
}
export async function contractsByMonth(year: string): Promise<MonthlyCount[]> {
  return (await http.get<MonthlyCount[]>('/reports/contracts-by-month/', { params: { year } })).data
}
export async function topManagers(
  start: string,
  end: string,
  limit: string,
): Promise<ManagerRank[]> {
  return (
    await http.get<ManagerRank[]>('/reports/top-managers/', {
      params: { start, end, limit: limit || undefined },
    })
  ).data
}
export async function quarterlyContracts(year: string, quarter: string): Promise<QuarterlyReport> {
  return (
    await http.get<QuarterlyReport>('/reports/quarterly-contracts/', { params: { year, quarter } })
  ).data
}
