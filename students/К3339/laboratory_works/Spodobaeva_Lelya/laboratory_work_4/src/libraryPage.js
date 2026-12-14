import { VAutocomplete, VCheckbox, VChip, VDataTable, VSelect, VTab, VTabs } from 'vuetify/components'
import { api, apiError, tokenConfig } from './api.js'
import { required } from './validation.js'
import LibraryDialog from './components/LibraryDialog.vue'
import LibraryPage from './components/LibraryPage.vue'

export const roomLabel = (room) => room ? room.room_number + ' · ' + room.name : '—'
export const bookLabel = (book) => book ? book.title + ' · ' + book.book_code : '—'
export const readerLabel = (reader) => reader ? reader.full_name + ' · ' + reader.card_number : '—'
export const indexById = (rows) => new Map(rows.map((row) => [row.id, row]))

const dateFormat = new Intl.DateTimeFormat('ru-RU', { dateStyle: 'medium', timeZone: 'Europe/Moscow' })
export function formatDate(value) {
  return value ? dateFormat.format(new Date(value)) : '—'
}

export function searchText(value) {
  return value.trim().toLocaleLowerCase('ru').replaceAll('ё', 'е')
}

export function openCopyIds(loans) {
  return new Set(loans.filter((loan) => !loan.closed_at).map((loan) => loan.copy))
}

export function copyStatus(copy, loanIds) {
  if (copy.written_off_at) return { text: 'Списан', color: 'error' }
  if (loanIds.has(copy.id)) return { text: 'Выдан', color: 'warning' }
  if (copy.current_room) return { text: 'В фонде', color: 'primary' }
  return { text: 'Без зала', color: 'secondary' }
}

export default {
  components: { LibraryPage, LibraryDialog, VAutocomplete, VCheckbox, VChip, VDataTable, VSelect, VTab, VTabs },
  data() {
    return {
      lists: {}, loading: true, loadError: '', notice: '', required,
      dialog: '', dialogError: '', saving: false, selected: null, draft: {},
    }
  },
  computed: {
    pageProps() {
      return { loading: this.loading, error: this.loadError, notice: this.notice }
    },
    dialogProps() {
      return { error: this.dialogError, saving: this.saving }
    },
  },
  mounted() {
    this.reload()
  },
  methods: {
    roomLabel,
    bookLabel,
    readerLabel,
    formatDate,
    async reload() {
      this.loading = true
      this.loadError = ''
      try {
        const responses = await Promise.all(this.resources.map((name) => api.get('/api/' + name + '/', tokenConfig())))
        this.lists = Object.fromEntries(this.resources.map((name, index) => [name, responses[index].data]))
      } catch (error) {
        this.loadError = apiError(error)
      } finally {
        this.loading = false
      }
    },
    open(kind, selected = null, draft = {}) {
      this.selected = selected
      this.draft = draft
      this.dialogError = ''
      this.dialog = kind
    },
    close() {
      if (!this.saving) this.dialog = ''
    },
    async save(method, path, data, message) {
      if (this.saving) return
      this.dialogError = ''
      this.saving = true
      try {
        const response = await api.request({ method, url: '/api/' + path, data, ...tokenConfig() })
        this.dialog = ''
        this.notice = typeof message === 'function' ? message(response.data) : message
        await this.reload()
      } catch (error) {
        this.dialogError = apiError(error)
      } finally {
        this.saving = false
      }
    },
  },
}
