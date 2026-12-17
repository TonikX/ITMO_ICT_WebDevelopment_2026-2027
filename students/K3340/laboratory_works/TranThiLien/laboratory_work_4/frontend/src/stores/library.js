import { defineStore } from 'pinia'
import { ref } from 'vue'
import http from '@/api/http'

/**
 * Справочники, которые нужны во многих формах (выпадающие списки, подписи):
 * залы, разделы, издательства, авторы, книги.
 */
export const useLibraryStore = defineStore('library', () => {
  const rooms = ref([])
  const sections = ref([])
  const publishers = ref([])
  const authors = ref([])
  const books = ref([])

  const lists = { rooms, sections, publishers, authors, books }

  async function load(name) {
    const { data } = await http.get(`/api/${name}/`)
    lists[name].value = data
    return data
  }

  async function loadAll(names = Object.keys(lists)) {
    await Promise.all(names.map(load))
  }

  const byId = (name, id) => lists[name].value.find((item) => item.id === id)

  const roomTitle = (id) => {
    const room = byId('rooms', id)
    return room ? `Зал ${room.room_number} «${room.name}»` : '—'
  }
  const bookTitle = (id) => byId('books', id)?.title || '—'
  const authorNames = (ids = []) =>
    ids.map((id) => byId('authors', id)?.full_name).filter(Boolean).join(', ') || '—'

  return {
    rooms, sections, publishers, authors, books,
    load, loadAll, byId, roomTitle, bookTitle, authorNames,
  }
})
