# Архитектура клиентской части (`src/`)

Клиентское приложение ИС «Библиотека» построено на базе **Vue 3** (`<script setup>`), **Vuetify 3**, **Pinia**, **Vue Router 4** и **Axios** и взаимодействует с REST API лабораторной работы №3 (DRF + Djoser).

## Структура модулей

```text
src/
├── main.js              # Точка входа: инициализация Vue, Pinia, Vue Router и Vuetify
├── App.vue              # Корневой компонент (<v-app>, <router-view>, глобальный v-snackbar)
├── plugins/
│   └── vuetify.js       # Конфигурация Vuetify 3, русская локаль, тема и значения по умолчанию
├── api/
│   ├── client.js        # Экземпляр Axios, request-перехватчик токена и разбор ошибок DRF
│   └── library.js       # Типизированные обёртки над всеми эндпоинтами auth/ и api/
├── stores/
│   ├── auth.js          # Pinia-хранилище сессии, профиля пользователя и роли (isLibrarian)
│   └── notify.js        # Pinia-хранилище глобальных уведомлений (v-snackbar)
├── router/
│   └── index.js         # Маршруты SPA и глобальный navigation guard (auth / guest / librarian)
├── layouts/
│   └── AppLayout.vue    # Основная оболочка приложения (боковое меню, верхняя панель, выход)
└── views/
    ├── LoginView.vue        # Авторизация (/login)
    ├── RegisterView.vue     # Регистрация нового пользователя (/register)
    ├── ProfileView.vue      # Личный кабинет, смена пароля, билет и книги на руках (/profile)
    ├── BooksView.vue        # Каталог изданий с фильтрацией и CRUD (/books)
    ├── BookDetailView.vue   # Карточка книги, распределение по залам, экземпляры (/books/:id)
    ├── HallsView.vue        # Список читальных залов и CRUD (/halls)
    ├── HallDetailView.vue   # Детали зала: закреплённые читатели и экземпляры (/halls/:id)
    ├── ReadersView.vue      # Учёт читателей, запись, перерегистрация, переводы (/readers)
    ├── LoansView.vue        # Журнал выдач, оформление выдачи, возврата и утраты (/loans)
    └── ReportsView.vue      # 5 аналитических выборок варианта 2 и месячный отчёт (/reports)
```

## Поток аутентификации и маршрутизации

1. При первом переходе глобальный перехватчик `router.beforeEach` вызывает `auth.init()`.
2. Если в `localStorage` сохранён ключ `auth_token`, `api/client.js` автоматически добавляет заголовок `Authorization: Token <token>` ко всем запросам, а `auth.fetchMe()` загружает актуальный профиль (`GET /auth/users/me/`).
3. Если токен недействителен, сессия очищается и пользователь перенаправляется на `/login`.
4. Маршруты с `meta.librarianOnly` (`/readers`, `/reports`) доступны только пользователям с флагом `user.is_librarian === true`; остальных guard перенаправляет на `/books`.

## Обработка ошибок

Все представления используют `useNotifyStore()` (`notify.success(...)`, `notify.error(err)`). При передаче объекта ошибки Axios функция `extractErrorMessage` из `src/api/client.js` преобразует ответы DRF (`detail`, `non_field_errors`, словари ошибок полей и сетевые ошибки) в понятные сообщения на русском языке.
