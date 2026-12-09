# Практика 4.2. Vue.js

На маршруте `/hi` Vue Router показывает компонент Hello. На `/warriors` представление Options API получает `results` через Axios, передаёт список через props, а форма уведомляет представление событием `created`. Успешный POST `/warrior/create1` вызывает повторный GET `/warriors/list/`. Страница использует компоненты Vuetify.

Backend упражнения воспроизводит два контракта официальной практики с DRF, миграцией и отдельной SQLite-базой. Доступ к репозиторию исходного учебного примера в браузере этой сессии отсутствовал. Исходная практика также предусматривает 15 учебных шагов Vue, которые рекомендуются для самостоятельного прохождения.

Из `practices/practice_4_2/backend` установите `requirements.txt`, выполните `python manage.py migrate` и `python manage.py runserver localhost:8000`. Из соседней папки `frontend` выполните `npm install`, `npm run dev`. Откройте обе страницы, создайте запись и убедитесь в статусах 201 и 200. Замена адреса frontend требует изменения разрешённого Origin.

[Задание](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/practice2/)

![Каталог воинов после POST и повторного GET](../img/lr4/practice42.png)
