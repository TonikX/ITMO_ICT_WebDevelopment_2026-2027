# Лабораторная работа 4. Клиентская часть «Администратор гостиницы»

**ФИО:** Журбина Марина Андреевна K3339
**Вариант:** 1 (Администратор гостиницы)

---

## Цель работы

Овладеть практическими навыками разработки клиентской части веб-приложения
и её взаимодействия с REST API: реализовать SPA на Vue.js 3, настроить
токенную авторизацию через Djoser, подключить библиотеку компонентов Vuetify
и описать интерфейсы в документации MkDocs.

## Задание

Клиентская часть приложения «Администратор гостиницы» (вариант 1) на Vue.js,
взаимодействующая с REST API, реализованным в [ЛР3](../lr3/report.md):
авторизация и регистрация, разделы «Номера», «Клиенты», «Служащие»,
«Проживания», «Уборки», «Отчёты» — в соответствии с согласованными
интерфейсами.

## Использованные технологии

| Слой | Технология | Роль |
| --- | --- | --- |
| Фреймворк | Vue 3 (Options API) | SPA, компоненты, реактивность |
| Сборка | Vite | dev-сервер и сборка |
| Маршрутизация | Vue Router | «страницы» SPA, навигационные guards |
| HTTP-клиент | Axios | запросы к API, перехватчики |
| UI-библиотека | Vuetify 3 | компоненты Material Design |
| Серверная часть | Django + DRF + Djoser (ЛР3) | REST API, токены |
| CORS | django-cors-headers | разрешение origin клиента |

## Структура проекта

```text
laboratory_work_4/
├── practice_4_2/            # практика 4.2: учебный проект vue-project (воины)
│   └── vue-project/
│       └── src/
│           ├── components/  # Hello, WarriorList, WarriorForm
│           └── views/       # Warriors
└── hotel_frontend/          # клиентское приложение ЛР4
    ├── index.html
    └── src/
        ├── main.js          # Vue + Router + Vuetify
        ├── App.vue          # каркас: шапка с навигацией + router-view
        ├── auth.js          # токен: реактивное состояние + localStorage
        ├── api/
        │   ├── http.js      # axios-инстанс: baseURL + перехватчики
        │   └── errors.js    # форматирование ошибок API
        ├── router/index.js  # маршруты + guard авторизации
        └── views/           # 9 страниц приложения
            ├── LoginView.vue
            ├── RegisterView.vue
            ├── ProfileView.vue
            ├── RoomsView.vue
            ├── ClientsView.vue
            ├── EmployeesView.vue
            ├── StaysView.vue
            ├── CleaningView.vue
            └── ReportsView.vue
```

## Запуск

Серверная часть (ЛР3) и клиентская часть запускаются параллельно:

```bash
# терминал 1: backend (порт 8000)
cd laboratory_work_3
.venv/Scripts/Activate.ps1
python manage.py runserver localhost:8000

# терминал 2: frontend (порт 5173)
cd laboratory_work_4/hotel_frontend
npm install
npm run dev
```

Приложение доступно на <http://localhost:5173>, API — на
<http://localhost:8000>.

## Реализованные интерфейсы

Описание разделов и используемых эндпоинтов — на странице
[«Интерфейсы и эндпоинты»](interfaces.md).
