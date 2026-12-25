# Практическая работа 4.2

Создано отдельное приложение Vue 3 с Vite, Vue Router, Axios и Vuetify.
Учебная тема — воины. Backend представляет собой минимальную локальную
адаптацию примера example_2310 из репозитория курса
[TonikX/ITMO_ICT_WebDevelopment_Examples](https://github.com/TonikX/ITMO_ICT_WebDevelopment_Examples).
Сохранены используемые поля модели Warrior, значения race, сериализатор и
два REST-эндпоинта. Остальные модели примера не нужны для этой практики;
создана отдельная миграция и SQLite-база. Оригинальный удалённый сервер
не используется.

## Маршруты

- /hi — компонент Hello.
- /warriors — представление Warriors.

## Компоненты

Warriors.vue содержит реактивный массив warriors, загружает его при mounted
и по кнопке. WarriorList получает массив через props и выводит его через v-for.
WarriorForm содержит форму с v-model, создаёт запись и сообщает родителю о
создании через emit('created'). После этого родитель повторяет GET.

```javascript
const response = await api.get('/warriors/list/')
this.warriors = response.data.results
```

| Метод | URL | Действие |
|---|---|---|
| GET | /warriors/list/ | Список (count, next, previous, results) |
| POST | /warrior/create1 | Создание воина |

При создании передаются name и race (s, d, t), возвращается 201 Created.
Пустое имя или неизвестная раса дают 400. Компоненты обрабатывают загрузку
и ошибки. Список показывает первые 20 записей в соответствии с методичкой.

## Проверка

Backend: 3 автоматических теста прошли. Сборка npm run build успешна.
Полную ручную проверку интерфейса и скриншоты необходимо сделать на Mac:
открыть /hi, /warriors, добавить воина, проверить POST 201 и GET 200 в Network.
