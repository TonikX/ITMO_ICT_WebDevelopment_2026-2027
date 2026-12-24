# API клиента «Типография»

Клиент обращается к серверу из ЛР3. В таблице приведены интерфейсы приложения и запросы, которые они выполняют. Полный контракт сервера описан в [документации API ЛР3](../lr3/api.md).

| № | Интерфейс | Метод и эндпоинт |
| --- | --- | --- |
| 1 | Регистрация | `POST /api/auth/users/` |
| 2 | Вход | `POST /api/auth/token/login/` |
| 3 | Профиль и выход | `GET`, `PATCH /api/auth/users/me/` · `POST /api/auth/token/logout/` |
| 4 | Авторы | `GET`, `POST /api/authors/` · `PUT`, `DELETE /api/authors/{id}/` |
| 5 | Сотрудники | `GET`, `POST /api/employees/` · `PUT`, `DELETE /api/employees/{id}/` |
| 6 | Контракты | `GET`, `POST /api/contracts/` · `PUT`, `DELETE /api/contracts/{id}/` |
| 7 | Книги | `GET`, `POST /api/books/` · `PUT`, `DELETE /api/books/{id}/` |
| 8 | Заказчики | `GET`, `POST /api/customers/` · `PUT`, `DELETE /api/customers/{id}/` |
| 9 | Заказы | `GET`, `POST /api/orders/` · `PUT`, `DELETE /api/orders/{id}/` |
| 10 | Финансовые транзакции | `GET`, `POST /api/financial-transactions/` · `PUT`, `DELETE /api/financial-transactions/{id}/` |
| 11 | Книги автора | `GET /api/reports/books-by-author/{author_id}/` |
| 12 | Ответственные редакторы по книгам | `GET /api/reports/responsible-editors/` |
| 13 | Количество редакторов по книгам | `GET /api/reports/editor-counts/` |
| 14 | Подписанные контракты по месяцам | `GET /api/reports/contracts-by-month/?year=…` |
| 15 | Рейтинг менеджеров | `GET /api/reports/top-managers/?start=…&end=…&limit=10` |
| 16 | Квартальный отчёт | `GET /api/reports/quarterly-contracts/?year=…&quarter=…` |

## Параметры фильтров

| Раздел | Параметры |
| --- | --- |
| Авторы | `last_name`, `email` |
| Сотрудники | `role` |
| Контракты | `manager`, `status`, `signed_on__gte`, `signed_on__lte` |
| Книги | `isbn`, `title__icontains`, `illustrated`, `contract` |
| Заказчики | `name__icontains`, `email` |
| Заказы | `customer`, `status`, `ordered_on__gte`, `ordered_on__lte` |
| Финансовые транзакции | `type`, `contract`, `order`, `transacted_on__gte`, `transacted_on__lte` |

Для закрытых запросов клиент передаёт заголовок `Authorization: Token <auth_token>`. Для справочников и отчётов требуется учётная запись с `is_staff=True`. Даты передаются в формате `YYYY-MM-DD`.

В профиле через `PATCH /api/auth/users/me/` доступно изменение электронной почты. Текущий сериализатор Djoser возвращает логин для просмотра.

Инструкции по запуску приведены в [отчёте ЛР4](report.md).
