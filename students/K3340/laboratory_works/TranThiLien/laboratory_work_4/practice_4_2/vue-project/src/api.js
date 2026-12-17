// Адрес API воинов из практической работы 3.2 (warriors_project, префикс /war/).
// Можно переопределить в файле .env: VITE_API_URL=http://127.0.0.1:8000/war
export const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/war'
