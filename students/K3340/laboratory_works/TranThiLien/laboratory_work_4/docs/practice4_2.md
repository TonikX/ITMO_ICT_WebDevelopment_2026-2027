# Практическая работа 4.2. Введение во Vue.js

Клиент: `practice_4_2/vue-project`. Серверная часть — проект `warriors_project`
из практической работы 3.2, скопирован в `practice_4_2/warriors_project` и дополнен
настройкой CORS (все адреса начинаются с `/war/`).

| Запрос клиента | Представление в `warriors_project` | Сериализатор |
| --- | --- | --- |
| `GET /war/warriors/list/` | `WarriorListAPIView` (`ListAPIView`) | `WarriorSerializer` (`fields = '__all__'`) |
| `POST /war/warriors/create/` | `WarriorCreateAPIView` (`CreateAPIView`) | `WarriorUpdateSerializer` (`name`, `race`, `level`, `profession`) |

---

## 1. Создание проекта

```bash
npm create vue@latest        # имя проекта: vue-project, Vue Router — Yes
cd vue-project
npm install
npm install axios
npm run dev                  # http://localhost:5173
```

Из шаблона удалены демонстрационные компоненты (`HelloWorld`, `TheWelcome`, `HomeView`, `AboutView`).

## 2. Первый компонент — `src/components/Hello.vue`

Три блока компонента: `template` (разметка), `script` (данные и логика), `style` (стили).

```vue
<template>
  <div class="hello">
    <h1>{{ title }}</h1>
    <p>Первый компонент на Vue.js. Нажатий: {{ count }}</p>
    <button @click="count++">Нажми меня</button>
  </div>
</template>

<script>
export default {
  name: 'Hello',
  data() {
    return { title: 'Привет, Vue!', count: 0 }
  },
}
</script>
```

## 3. Роутер — `src/router/index.js`

```js
import { createRouter, createWebHistory } from 'vue-router'
import Hello from '../components/Hello.vue'
import Warriors from '../views/Warriors.vue'

const routes = [
  { path: '/', redirect: '/warriors' },
  { path: '/hi', component: Hello },
  { path: '/warriors', component: Warriors },
]

export default createRouter({ history: createWebHistory(), routes })
```

`src/main.js` подключает роутер: `createApp(App).use(router).mount('#app')`,
а `App.vue` выводит текущую страницу через `<router-view />`.

## 4. Представления и компоненты

- **Представление** (`src/views`) — страница, на которую ведёт маршрут.
- **Компонент** (`src/components`) — переиспользуемая часть страницы.

## 5. Получение и отображение данных

### 5.1 Представление `src/views/Warriors.vue`

```js
async fetchWarriors() {
  try {
    const response = await axios.get(`${API_URL}/warriors/list/`)
    // ListAPIView без пагинации возвращает массив, с пагинацией — { results: [...] }
    this.warriors = Array.isArray(response.data) ? response.data : response.data.results
  } catch (e) {
    alert('Ошибка')
  }
},
mounted() {
  this.fetchWarriors()
}
```

Адрес API вынесен в `src/api.js` (по умолчанию `http://127.0.0.1:8000/war`,
переопределяется переменной `VITE_API_URL`).

### 5.2 Компонент списка `WarriorList.vue`

Принимает `props: { warriors: { type: Array, required: true } }` и выводит
воинов таблицей через `v-for`. Сервер возвращает код расы (`s`, `d`, `t`),
метод `raceTitle()` показывает вместо него название: студент, разработчик, тимлид.

### 5.3 Компонент формы `WarriorForm.vue`

Поля `name`, `race` и `level` связаны с данными через `v-model`, форма отправляется
`@submit.prevent="createWarrior"`:

```js
await axios.post(`${API_URL}/warriors/create/`, this.warrior)   // {name, race, level}
this.$emit('created')   // представление перезагружает список
```

Ошибка валидации сервера выводится под формой.

Раса выбирается из значений модели `Warrior`: `s` — студент, `d` — разработчик, `t` — тимлид.

## 6. Результат

Запуск: сначала `warriors_project` (`python manage.py runserver`), затем клиент
(`npm run dev`). CORS в `warriors_project` настроен так же, как описано в
[практической работе 4.3](practice4_3.md). Новый воин, созданный из формы,
сохраняется в базе и сразу появляется в списке:

![Воины](img/p42.png)
