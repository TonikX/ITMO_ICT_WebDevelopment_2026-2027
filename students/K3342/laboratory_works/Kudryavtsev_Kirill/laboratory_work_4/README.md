# ЛР4. Товарно-сырьевая биржа

Кудрявцев Кирилл, К3342, WEB 2.3. Вариант 13.

Клиент на Vue 3 и Vuetify работает с сервером из соседней папки `laboratory_work_3`. Для запуска нужны Python 3.10, PostgreSQL, Node.js 22.12+ и npm.

## Сервер

В первом терминале откройте папку `laboratory_work_4`. Если база и `.env` ещё не настроены, выполните [инструкции ЛР3](../laboratory_work_3/README.md). В этой версии в зависимости сервера добавлен `django-cors-headers`.

```sh
cd ../laboratory_work_3
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:9030
```

## Клиент

Во втором терминале из папки `laboratory_work_4` выполните команды

```sh
npm ci
npm run dev
```

Откройте [биржу](http://127.0.0.1:5173/) и зарегистрируйтесь. На пустой базе сначала добавьте контору и брокера, затем производителя и товар. Создайте торги и добавьте партию. По её номеру открывается карточка с составом и стоимостью.

Команда `npm run build` собирает приложение в `dist`. Для проверки собранной версии остановите сервер Vite и запустите `npm run preview`.

[Отчёт со снимками экранов](../../../../../docs/lr4/report.md) · [Практика 4.2](../../../practical_works/Kudryavtsev_Kirill/practice_4_2/README.md)

[Фотография поля на странице входа](https://images.unsplash.com/photo-1500382017468-9049fed747ef) — Unsplash.
