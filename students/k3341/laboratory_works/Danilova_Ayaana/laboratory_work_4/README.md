# Типография. Лабораторная работа 4

Клиент типографии на Vue 3, TypeScript, Vite, Vue Router, Vuetify 3 и Axios. Он подключается к API Django из лабораторной работы 3. В приложении можно войти, работать со справочниками, книгами и заказами и получать отчёты по контрактам.

## Интерфейсы

| № | Интерфейс | Метод и эндпоинт |
| --- | --- | --- |
| 1 | Регистрация | `POST /api/auth/users/` |
| 2 | Вход | `POST /api/auth/token/login/` |
| 3 | Профиль и выход | `GET`, `PATCH /api/auth/users/me/`; `POST /api/auth/token/logout/` |
| 4 | Авторы | `GET`, `POST /api/authors/`; `PUT`, `DELETE /api/authors/{id}/` |
| 5 | Сотрудники | `GET`, `POST /api/employees/`; `PUT`, `DELETE /api/employees/{id}/` |
| 6 | Контракты | `GET`, `POST /api/contracts/`; `PUT`, `DELETE /api/contracts/{id}/` |
| 7 | Книги | `GET`, `POST /api/books/`; `PUT`, `DELETE /api/books/{id}/` |
| 8 | Заказчики | `GET`, `POST /api/customers/`; `PUT`, `DELETE /api/customers/{id}/` |
| 9 | Заказы | `GET`, `POST /api/orders/`; `PUT`, `DELETE /api/orders/{id}/` |
| 10 | Финансовые транзакции | `GET`, `POST /api/financial-transactions/`; `PUT`, `DELETE /api/financial-transactions/{id}/` |
| 11 | Книги автора | `GET /api/reports/books-by-author/{author_id}/` |
| 12 | Ответственные редакторы по книгам | `GET /api/reports/responsible-editors/` |
| 13 | Количество редакторов по книгам | `GET /api/reports/editor-counts/` |
| 14 | Подписанные контракты по месяцам | `GET /api/reports/contracts-by-month/?year=…` |
| 15 | Рейтинг менеджеров | `GET /api/reports/top-managers/?start=…&end=…&limit=10` |
| 16 | Квартальный отчёт | `GET /api/reports/quarterly-contracts/?year=…&quarter=…` |

Списки фильтруются на сервере. Поиск по названию книги и наименованию заказчика использует `title__icontains` и `name__icontains` из ЛР3. В профиле стандартный сериализатор Djoser разрешает менять электронную почту. Логин доступен для просмотра, а имя и фамилия потребуют поддержки в API.

## Как запустить

### Сервер ЛР3

Запустите PostgreSQL и создайте базу `print_shop`. В папке `laboratory_work_3` задайте настройки подключения в локальном файле `.env`. Для локального запуска установите `DJANGO_DEBUG=1`. При необходимости задайте `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` и `POSTGRES_PORT`. По умолчанию сервер ищет PostgreSQL на порту 5433.

Выполните из папки `laboratory_work_3` в активном окружении Python 3.10 или новее.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Для просмотра списков, CRUD и отчётов войдите под учётной записью с флагом `is_staff`. Обычная учётная запись, созданная через форму регистрации, получает ответ `403` на эти запросы.

### Клиент ЛР4

Используйте Node.js LTS версии 24.12 или новее. Выполните в папке `laboratory_work_4`.

```powershell
npm install
npm run dev
```

Откройте `http://localhost:5173`. По умолчанию клиент обращается к `http://127.0.0.1:8000/api`. Для другого адреса скопируйте `.env.example` в `.env.local` и измените `VITE_API_BASE_URL`. Значение видно в браузере.

Сервер ЛР3 разрешает CORS для `http://localhost:5173` и `http://127.0.0.1:5173`. Если запускаете клиент на другом порту, добавьте его адрес в `CORS_ALLOWED_ORIGINS` в локальном окружении сервера.

## Как проверить

```powershell
npm run lint
npm run type-check
npm run build
```

Подписи для иллюстраций находятся в [странице отчёта MkDocs](../../../../../docs/lr4/report.md).
