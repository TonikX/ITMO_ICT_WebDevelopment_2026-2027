/**
 * Клиентские функции для всех эндпоинтов REST API лабораторной работы №3:
 * аутентификация Djoser, залы, книги, экземпляры, читатели, выдачи и отчёты.
 */
import api from './client'

// --- Аутентификация и профиль (Djoser) ---
export const loginApi = (credentials) => api.post('/auth/token/login/', credentials)
export const logoutApi = () => api.post('/auth/token/logout/')
export const registerApi = (payload) => api.post('/auth/users/', payload)
export const getMeApi = () => api.get('/auth/users/me/')
export const updateMeApi = (payload) => api.patch('/auth/users/me/', payload)
export const setPasswordApi = (payload) => api.post('/auth/users/set_password/', payload)

// --- Читальные залы ---
export const getHalls = (params) => api.get('/api/halls/', { params })
export const getHall = (id) => api.get(`/api/halls/${id}/`)
export const getHallReaders = (id) => api.get(`/api/halls/${id}/readers/`)
export const createHall = (data) => api.post('/api/halls/', data)
export const updateHall = (id, data) => api.patch(`/api/halls/${id}/`, data)
export const deleteHall = (id) => api.delete(`/api/halls/${id}/`)

// --- Книги (издания) ---
export const getBooks = (params) => api.get('/api/books/', { params })
export const getBook = (id) => api.get(`/api/books/${id}/`)
export const getBookHalls = (id) => api.get(`/api/books/${id}/halls/`)
export const createBook = (data) => api.post('/api/books/', data)
export const updateBook = (id, data) => api.patch(`/api/books/${id}/`, data)
export const deleteBook = (id) => api.delete(`/api/books/${id}/`)

// --- Экземпляры книг и движения фонда ---
export const getCopies = (params) => api.get('/api/copies/', { params })
export const receiveCopy = (data) => api.post('/api/copies/receive/', data)
export const transferCopy = (id, data) => api.post(`/api/copies/${id}/transfer/`, data)
export const writeOffCopy = (id, data) => api.post(`/api/copies/${id}/write-off/`, data)
export const getMovements = (params) => api.get('/api/movements/', { params })

// --- Читатели ---
export const getReaders = (params) => api.get('/api/readers/', { params })
export const getReader = (id) => api.get(`/api/readers/${id}/`)
export const updateReader = (id, data) => api.patch(`/api/readers/${id}/`, data)
export const enrollReader = (data) => api.post('/api/readers/enroll/', data)
export const renewReader = (id, data = {}) => api.post(`/api/readers/${id}/renew/`, data)
export const transferReaderHall = (id, data) => api.post(`/api/readers/${id}/transfer-hall/`, data)
export const excludeReader = (id) => api.post(`/api/readers/${id}/exclude/`)
export const excludeOverdueReaders = () => api.post('/api/readers/exclude-overdue/')

// --- Выдачи и возвраты ---
export const getLoans = (params) => api.get('/api/loans/', { params })
export const issueLoan = (data) => api.post('/api/loans/issue/', data)
export const returnLoan = (id) => api.post(`/api/loans/${id}/return/`)
export const markLoanLost = (id, data = {}) => api.post(`/api/loans/${id}/mark-lost/`, data)

// --- Аналитические отчёты ---
export const getReaderBooksReport = (readerId) =>
  api.get('/api/reports/reader-books/', {
    params: readerId ? { reader_id: readerId } : {},
  })
export const getOverdueReadersReport = () => api.get('/api/reports/overdue-readers/')
export const getRareBookHoldersReport = () => api.get('/api/reports/rare-book-holders/')
export const getReadersUnder20Report = () => api.get('/api/reports/under-20/')
export const getEducationStatsReport = () => api.get('/api/reports/education-stats/')
export const getMonthlyReport = (year, month) =>
  api.get('/api/reports/monthly/', {
    params: { year, month },
  })
