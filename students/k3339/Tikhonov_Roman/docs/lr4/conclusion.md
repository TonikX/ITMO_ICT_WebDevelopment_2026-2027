# ЛР4. Вывод

Реализована клиентская часть "Биржи труда" средствами Vue 3 поверх REST
API ЛР3: SPA с авторизацией по токенам Djoser, восемь разделов
интерфейсов (учётная запись, справочники, работодатели, вакансии,
соискатели, заявки, курсы и пособия, отчёты), библиотека компонентов
Vuetify, настройка CORS на сервере. Все бизнес-правила (закрытие
вакансии при принятии заявки, перенос разряда после курса, авто-сумма
пособия 60% от зарплаты, уникальности и валидация) остались на сервере:
клиент отображает данные и перечитывает их после мутаций.

В ходе выполнения работы освоены: компонентный подход Vue (SFC, Options
API, props вниз и события вверх), реактивность и computed, Vue Router
(маршруты с параметрами, ленивые импорты, навигационный guard), работа с
REST API через axios (инстанс с baseURL, интерцепторы токена и 401),
токенная аутентификация Djoser, Vuetify (v-table, v-dialog, v-select,
v-chip, v-alert), настройка CORS (django-cors-headers, preflight),
прод-сборка Vite и документирование в MkDocs.

## Экран -> эндпоинт

| Экран | Эндпоинты |
| --- | --- |
| Вход / регистрация | POST /auth/token/login/, POST /auth/users/ |
| Профиль | GET/PATCH /auth/users/me/, POST /auth/users/set_password/ |
| Профессии, уровни | /api/professions/, /api/educations/ |
| Работодатели | /api/employers/ (+ /{id}/ с вложенными вакансиями) |
| Вакансии | /api/vacancies/, /api/analytics/high-education-vacancies/ |
| Соискатели | /api/applicants/ (+ /{id}/ с вложенными историями) |
| Заявки | /api/applications/ (PATCH для статуса) |
| Курсы, записи | /api/courses/, /api/enrollments/ |
| Пособия | /api/allowances/, /api/analytics/active-allowances/ |
| Отчёты | /api/analytics/professions-without-vacancies/, matching-vacancies/, /api/reports/employers-open-vacancies/ |
