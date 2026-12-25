# Лабораторная работа 4 — GameShelf

Арсений Мульдияров, K3341. Клиент для REST API библиотеки видеоигр из ЛР3.
Vue 3, Vue Router, Axios, Vuetify. Практики и согласованный список интерфейсов
находятся в этой же папке. Практика 4.1 пропущена (необязательная).

## Размещение и подготовка

Папка laboratory_work_4 должна лежать рядом с laboratory_work_3:
student/K3341/Muldiyarov_Arseniy/laboratory_work_4.
В PyCharm откройте корневую папку репозитория и активируйте прежнее .venv.
Для Vue требуется Node.js 22.12+ (ветка 22) или 24.12+.
При необходимости установите Node.js с https://nodejs.org/.

## Основная часть — запуск сервера

Откройте Docker Desktop. В терминале из laboratory_work_4:

```bash
python -m pip install -r ../laboratory_work_3/requirements.txt -r requirements.txt
cp backend_update/*.py ../laboratory_work_3/game_library/config/
cd ../laboratory_work_3
cp -n .env.example .env
docker compose up -d --wait
cd game_library
python manage.py migrate --settings=config.lab4_settings
python manage.py runserver 8004 --settings=config.lab4_settings
```

Если каталог в БД пуст, перед runserver выполните:
`python manage.py seed_demo --settings=config.lab4_settings`.
Для управления каталогом используйте существующую учётную запись администратора
или создайте её: `python manage.py createsuperuser --settings=config.lab4_settings`.
Не удаляйте существующую базу. Для проверки обычных прав зарегистрируйте
отдельного пользователя через клиент.

Профиль lab4_settings наследует настройки ЛР3. Модели и данные остаются прежними.
При обычном запуске ЛР3 можно по-прежнему не указывать профиль.

## Основная часть — запуск клиента

Во втором терминале (из laboratory_work_4):

```bash
cd frontend
npm ci
npm run dev
```

Откройте http://localhost:5173/. Порт 5173 должен быть свободен.
По умолчанию клиент обращается к http://127.0.0.1:8004.
Если адрес отличается, создайте frontend/.env.local на основе .env.example.
Проверка: `npm test`, `npm run build`.

## Практика 4.2 (отдельно от основной части)

Остановите основной клиент (Control+C) перед запуском практики на том же порту.
Из laboratory_work_4 в первом терминале с активным .venv:

```bash
python -m pip install -r requirements.txt
cd practice_4_2/backend
python manage.py migrate
python manage.py test
python manage.py runserver localhost:8000
```

Из laboratory_work_4 во втором терминале:

```bash
cd practice_4_2/frontend
npm ci
npm run dev
```

Откройте http://localhost:5173/hi и http://localhost:5173/warriors.
Добавьте воина через форму. Проверка GET 200 и POST 201 в Network.

## Практика 4.3

Запустите сервер основной части с lab4_settings.
Команды проверки CORS приведены в docs/practice43.md.

## Документация

Из laboratory_work_4:

```bash
python -m mkdocs serve -a 127.0.0.1:8001
```

Откройте http://127.0.0.1:8001/.
План скриншотов и перенос в общий отчёт — docs/testing.md.
