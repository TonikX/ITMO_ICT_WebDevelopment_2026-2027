# Практика 4.2 — Vue.js: маршруты и форма воинов

Учебный frontend на Vue 3, Vue Router, Vite и Vuetify. Реализованы две страницы:

- `/hi` — простое приветствие для знакомства с компонентом и маршрутизацией;
- `/warriors` — загрузка списка воинов запросом `GET /warriors/list/` и форма создания через `POST /warrior/create1`.

Форма отправляет JSON `{ "name": "...", "race": "s|d|t" }`. Значения расы: `s` — студент, `d` — разработчик, `t` — тимлид. После успешного POST список обновляется GET-запросом. Интерфейс показывает ошибки сервера и сетевого соединения.

## Требования

Node.js и npm. Зависимости: Vue 3, Vue Router 4, Vuetify 3, Vite 6 и MDI font.

## Установка и запуск

```bash
npm install
npm run dev
```

Открой адрес Vite, затем `/hi` или `/warriors`. Backend практики должен работать отдельно на `http://localhost:8000` и предоставлять указанные endpoints. При запуске frontend на другом origin backend должен разрешать CORS для адреса Vite.

## Сборка

```bash
npm run build
```

## Структура

```text
src/
  components/WarriorForm.vue
  views/HelloView.vue
  views/WarriorsView.vue
  App.vue
  main.js
```
