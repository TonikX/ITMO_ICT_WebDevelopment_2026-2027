# Практика 4.2. Введение во Vue.js

Практика выполнена по методичке: каркас проекта, компонент и маршруты,
учебный warriors-backend из репозитория примеров курса, экран списка воинов,
подключение Vuetify.

## Каркас проекта

Проект создан генератором create-vue (npm create vue@latest): JavaScript без
TypeScript, Vue Router включён, остальные опции выключены. Затем установлены
axios и vuetify с @mdi/font. Проект: practical_works/vue-project.

Первый компонент src/components/Hello.vue (три секции SFC: template, script,
style) и маршруты в src/router/index.js:

- / - стартовая страница шаблона
- /hi - Hello.vue
- /warriors - учебный экран воинов

## Учебный backend

Из репозитория TonikX/ITMO_ICT_WebDevelopment_Examples взят example_2310
(приложение warriors_app: воины с расами s/d/t). Для него созданы отдельные
настройки practice_settings.py (SQLite-база practice.sqlite3, пагинация
LimitOffset 20, CORS_ALLOWED_ORIGINS для localhost:5173) и practice_urls.py
с двумя маршрутами:

- GET /warriors/list/ - список (формат {count, next, previous, results})
- POST /warrior/create1 - создание воина

Эндпоинт создания без завершающего слеша - как в исходном проекте примеров.

## Экран воинов

WarriorsView (страница) - грузит список через axios, хранит состояние;
WarriorList (props: warriors) - отображение; WarriorForm (v-model поля,
событие created) - создание. После успешного POST список перечитывается:
сервер - источник истины.

Пагинация бэкенда проявилась в клиенте: из ответа берётся response.data.results.


## Подключение Vuetify

Установлены vuetify и @mdi/font. Создан src/plugins/vuetify.js
(createVuetify со всеми компонентами и директивами), плагин подключён в
main.js через app.use(vuetify), App.vue обёрнут в v-app/v-main. Обычная
кнопка экрана воинов заменена на v-btn - компоненты библиотеки доступны
во всех шаблонах через глобальную регистрацию плагина.


## Туториал vuejs.org

Пройдены 15 заданий официального туториала (Options API): интерполяция,
реактивность, computed, условный рендеринг, списки, события, формы,
слоты, props и emits. Список освоенных тем:

| Задание | Что освоено |
| --- | --- |
| 1-3 | интерполяция, реактивное состояние, декларативный рендеринг |
| 4-6 | условный рендеринг, списки с :key, вычисляемые свойства |
| 7-9 | события, формы с v-model, условные ветки шаблона |
| 10-12 | props, передача данных вниз, emits |
| 13-15 | слоты, вложенные компоненты, сборка мини-приложения |
