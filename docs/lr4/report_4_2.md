
# Практическое занятие № 4.2

## Введение во Vue.js

**Студент:** Нгуен Динь Нам  
**Группа:** К3340

## Цель работы

Получить представление о работе Vue.js, освоить создание компонентов, маршрутизацию и взаимодействие клиентской части приложения с REST API.

### 1. Подготовка к работе

Для создания проекта Vue.js используются Node.js и пакетный менеджер npm. Перед началом работы проверены установленные версии:

```powershell
node --version
npm.cmd --version
```

В каталоге `task_4_2` создан проект `vue-project` с помощью утилиты `create-vue`:

```powershell
npm.cmd create vue@latest vue-project
```

При настройке проекта выбран JavaScript без TypeScript и подключён Vue Router для организации навигации между страницами. Остальные дополнительные возможности на данном этапе не используются.

![Создание проекта Vue.js](img/task_4_2/image-1.png)

После создания проекта установлены его зависимости и библиотека Axios, которая будет использоваться для отправки HTTP-запросов.

```powershell
cd vue-project
npm.cmd install
npm.cmd install axios
```

Сервер разработки запускается с помощью Vite:

```powershell
npm.cmd run dev
```

![Запуск сервера разработки Vite](img/task_4_2/image-2.png)

После запуска сервера в браузере открывается стартовая страница Vue.js.

![Стартовая страница Vue.js](img/task_4_2/image-3.png)


### 2. Vue.js DevTools

Для работы с компонентами установлено расширение Vue.js DevTools. Оно позволяет просматривать дерево компонентов приложения, их свойства и состояние.

Панель Vue доступна в инструментах разработчика браузера.

![Панель Vue.js DevTools](img/task_4_2/image-4.png)


### 3. Компоненты и роутинг

#### 3.1. Создание первого компонента

В каталоге `src/components` создан компонент `Hello.vue`, который отображает приветствие.

```vue
<template>
    <div>
        <h1>Привет, это твой первый компонент</h1>
    </div>
</template>

<script>
export default {
    name: 'Hello'
}
</script>

<style scoped>
</style>
```

Компонент состоит из трёх частей: `template` определяет разметку, `script` содержит логику, а `style` используется для оформления. Атрибут `scoped` ограничивает действие стилей текущим компонентом.

#### 3.2. Создание роутера

Для навигации между страницами используется Vue Router. В файле `src/router/index.js` определён маршрут `/hi`, которому соответствует компонент `Hello`.

```javascript
import Hello from '@/components/Hello.vue'
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
    {
        path: '/hi',
        component: Hello
    }
]

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes
})

export default router
```

Функция `createRouter()` создаёт маршрутизатор на основе массива маршрутов, а `createWebHistory()` обеспечивает работу с URL и историей браузера.

В файле `src/main.js` маршрутизатор подключается к приложению через метод `use()`.

```javascript
import { createApp } from 'vue'
import App from './App.vue'
import './assets/main.css'
import router from './router'

createApp(App).use(router).mount('#app')
```

В корневом компоненте `App.vue` используется `router-view`, в котором отображается компонент выбранного маршрута.

```vue
<template>
    <div class="app">
        <router-view />
    </div>
</template>
```

#### 3.3. Проверка маршрута

При переходе по адресу `http://localhost:5173/hi` маршрутизатор выбирает компонент `Hello.vue` и отображает его содержимое на странице.

![Отображение компонента Hello по маршруту /hi](img/task_4_2/image-5.png)


### 4. Разделение компонентов на views и components

В проекте компоненты разделяются по назначению. Каталог `src/views` содержит представления отдельных страниц, связанных с маршрутами приложения. В каталоге `src/components` находятся компоненты, которые можно использовать внутри этих страниц.

Представление `Warriors.vue` будет отвечать за получение данных и управление списком персонажей. Компонент `WarriorList.vue` будет отображать список, а `WarriorForm.vue` — содержать форму добавления новой записи.

Такое разделение позволяет изменять отдельные части интерфейса независимо друг от друга.


### 5. Подготовка локального backend

Для работы с HTTP-запросами используется локальный backend из репозитория учебных примеров.

```powershell
git clone https://github.com/TonikX/ITMO_ICT_WebDevelopment_Examples.git
cd ITMO_ICT_WebDevelopment_Examples/example_2310
```

В каталоге `example_2310` создано отдельное виртуальное окружение и установлены необходимые библиотеки.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install "Django>=5.2,<5.3" djangorestframework django-cors-headers django-filter Pillow
```

Для запуска учебного приложения созданы два файла:

- `practice_settings.py` — настройки Django, REST Framework, базы данных и CORS;
- `practice_urls.py` — маршруты используемых API-методов.

В качестве базы данных используется SQLite. Данные хранятся в отдельном файле `practice.sqlite3`, поэтому учебное приложение не зависит от базы данных лабораторной работы № 3.

В настройках CORS разрешены запросы с адреса клиентского приложения:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173"
]
```

В файле `practice_urls.py` определены два маршрута:

```python
from django.urls import path
from warriors_app.views import WarriorListAPIView, WarriorCreateAPIView

urlpatterns = [
    path("warriors/list/", WarriorListAPIView.as_view()),
    path("warrior/create1", WarriorCreateAPIView.as_view()),
]
```

GET-запрос возвращает список персонажей, а POST-запрос создаёт новую запись.

Для создания таблиц базы данных выполнены миграции:

```powershell
python manage.py migrate --settings=practice_settings
```

После этого локальный сервер запущен командой:

```powershell
python manage.py runserver localhost:8000 --settings=practice_settings
```

![Запуск локального backend](img/task_4_2/image-6.png)

Работа API проверена по адресу `http://localhost:8000/warriors/list/`. Сервер возвращает JSON-ответ с полями `count`, `next`, `previous` и `results`.

![Результат GET-запроса к API](img/task_4_2/image-7.png)

На момент первого запуска список персонажей пуст, поскольку база данных ещё не содержит записей.


### 6. Создание компонентов и представления для получения и отображения данных

#### 6.1. Создание представления

В каталоге `src/views` создано представление `Warriors.vue`. Оно объединяет форму добавления персонажа и компонент отображения списка.

Данные хранятся в реактивном массиве `warriors`, объявленном в методе `data()`.

Для получения списка используется асинхронный метод `fetchWarriors()`:

```javascript
async fetchWarriors() {
    this.error = ''

    try {
        const response = await axios.get(
            'http://localhost:8000/warriors/list/'
        )

        this.warriors = response.data.results
    } catch (e) {
        this.error =
            'Не удалось получить список воинов. Проверьте backend и CORS.'
    }
}
```

При открытии страницы хук `mounted()` автоматически вызывает этот метод. После получения ответа массив обновляется, а Vue отображает новые данные в интерфейсе.

#### 6.2. Создание компонента отображения данных

Компонент `WarriorList.vue` получает массив персонажей от родительского компонента через `props`.

```javascript
props: {
    warriors: {
        type: Array,
        required: true
    }
}
```

Директива `v-for` перебирает элементы массива и отображает имя и расу каждого персонажа. Атрибут `key` связывает элемент интерфейса с идентификатором записи.

```vue
<div v-for="warrior in warriors" :key="warrior.id" class="warrior">
    <div><strong>Имя:</strong> {{ warrior.name }}</div>
    <div><strong>Раса:</strong> {{ warrior.race }}</div>
</div>
```

#### 6.3. Создание формы добавления персонажа

В компоненте `WarriorForm.vue` реализована форма с двумя полями: имя и раса персонажа. Директива `v-model` связывает введённые значения с объектом `warrior`.

При отправке формы метод `createWarrior()` выполняет POST-запрос к backend.

```javascript
await axios.post(
    'http://localhost:8000/warrior/create1',
    {
        name: this.warrior.name,
        race: this.warrior.race
    }
)
```

Во время выполнения запроса кнопка создания блокируется, чтобы предотвратить повторную отправку формы.

После успешного ответа поля очищаются, а событие `created` передаётся родительскому компоненту:

```javascript
this.warrior = {
    name: '',
    race: ''
}

this.$emit('created')
```

Представление `Warriors.vue` обрабатывает это событие и повторно загружает список.

#### 6.4. Настройка маршрута

В файл `src/router/index.js` добавлен маршрут `/warriors`, связанный с представлением `Warriors.vue`.

```javascript
routes: [
    { path: '/hi', component: Hello },
    { path: '/warriors', component: Warriors }
]
```

Ранее созданный маршрут `/hi` остаётся доступным.


### 7. Запуск разработанного представления и компонентов

Клиентская и серверная части приложения запущены в отдельных терминалах. Представление доступно по адресу `http://localhost:5173/warriors`.

При первом открытии страницы выполняется GET-запрос. Форма добавления отображается, а список персонажей первоначально пуст.

![Исходное состояние представления Warriors](img/task_4_2/image-8.png)

Для проверки формы создан персонаж с именем «Нам» и расой `developer`. После успешной отправки данные появились в списке, а поля формы очистились.

![Добавление персонажа через форму](img/task_4_2/image-9.png)

На вкладке Network зарегистрированы два запроса: POST со статусом HTTP 201 и последующий GET со статусом HTTP 200.

![Проверка POST- и GET-запросов](img/task_4_2/image-10.png)

После обновления страницы созданная запись сохраняется, поскольку данные находятся в базе данных SQLite.

Также проверена сборка клиентской части:

```powershell
npm.cmd run build
```

Vite формирует готовые файлы приложения в каталоге `dist`.

![Результат сборки проекта Vue.js](img/task_4_2/image-11.png)

## 8. Подключение Vuetify

Для оформления интерфейса была установлена библиотека Vuetify.

В файле `main.js` подключены стили, компоненты и директивы
Vuetify. В корневом компоненте `App.vue` добавлены
`v-app` и `v-main`, внутри которых отображаются страницы приложения.

Обычные кнопки загрузки списка и создания воина заменены
компонентами `v-btn`. При этом логика взаимодействия
с REST API осталась без изменений.

![Интерфейс с использованием Vuetify](img/task_4_2/image-12.png)
