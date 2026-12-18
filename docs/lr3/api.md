# Print Shop REST API

| Endpoint | Метод | Описание |
| --- | --- | --- |
| `/api/auth/users/` | POST | Регистрация: `username`, `password`. |
| `/api/auth/token/login/` | POST | Получить `auth_token` по `username` и `password`. |
| `/api/auth/token/logout/` | POST | Отозвать текущий токен. |
| `/api/auth/users/me/` | GET, PUT, PATCH, DELETE | Просмотр, изменение и удаление своей учётной записи. |
| `/api/` | GET | Список ресурсов. |
| `/api/authors/` | GET, POST | Авторы: список и создание. Фильтры: `last_name`, `last_name__icontains`, `email`. |
| `/api/authors/{id}/` | GET, PUT, PATCH, DELETE | Авторы: просмотр, изменение и удаление. |
| `/api/employees/` | GET, POST | Сотрудники: список и создание. Фильтры: `role`, `email`. |
| `/api/employees/{id}/` | GET, PUT, PATCH, DELETE | Сотрудники: просмотр, изменение и удаление. |
| `/api/contracts/` | GET, POST | Контракты: список и создание. Фильтры: `manager`, `status`, `signed_on__gte`, `signed_on__lte`. |
| `/api/contracts/{id}/` | GET, PUT, PATCH, DELETE | Контракты: просмотр, изменение и удаление. |
| `/api/books/` | GET, POST | Книги с авторами и редакторами: список и создание. Фильтры: `isbn`, `title__icontains`, `illustrated`, `contract`. |
| `/api/books/{id}/` | GET, PUT, PATCH, DELETE | Книги с авторами и редакторами: просмотр, изменение и удаление. |
| `/api/customers/` | GET, POST | Заказчики: список и создание. Фильтры: `name__icontains`, `email`. |
| `/api/customers/{id}/` | GET, PUT, PATCH, DELETE | Заказчики: просмотр, изменение и удаление. |
| `/api/orders/` | GET, POST | Заказы с позициями: список и создание. Фильтры: `customer`, `status`, `ordered_on__gte`, `ordered_on__lte`. |
| `/api/orders/{id}/` | GET, PUT, PATCH, DELETE | Заказы с позициями: просмотр, изменение и удаление. |
| `/api/financial-transactions/` | GET, POST | Финансовые транзакции: список и создание. Фильтры: `type`, `contract`, `order`, `transacted_on__gte`, `transacted_on__lte`. |
| `/api/financial-transactions/{id}/` | GET, PUT, PATCH, DELETE | Финансовые транзакции: просмотр, изменение и удаление. |
| `/api/reports/books-by-author/{author_id}/` | GET | Книги указанного автора. |
| `/api/reports/responsible-editors/` | GET | Ответственный редактор каждой книги. |
| `/api/reports/editor-counts/` | GET | Количество редакторов по каждой книге. |
| `/api/reports/contracts-by-month/?year=2026` | GET | Число подписанных контрактов за каждый из 12 месяцев. |
| `/api/reports/top-managers/?start=2026-01-01&end=2026-03-31&limit=10` | GET | Рейтинг менеджеров по числу подписанных контрактов; обе даты включены. |
| `/api/reports/quarterly-contracts/?year=2026&quarter=1` | GET | Подписанные контракты с книгами, авторами, редакторами, страницами и иллюстрациями; итоги за три месяца. |

Для закрытых маршрутов передавайте `Authorization: Token <auth_token>`. Для бизнес-ресурсов и отчётов
учётной записи Django требуется `is_staff=True`. Должность в справочнике сотрудников не выдаёт права доступа.

- Создайте контракт в статусе `draft`, затем книгу с этим контрактом. При переводе контракта в `signed` укажите
  `signed_on` (дата подписи менеджера); у каждого автора книги должен стоять `contract_signed=true`.
- Поле `authors` книги принимает список объектов `author`, `position`, `royalty_share`, `contract_signed`.
  Позиции начинаются с 1, сумма долей равна 100, доли не возрастают с увеличением позиции.
- Поле `editors` книги принимает список объектов `editor`, `is_responsible`; ответственный ровно один.
- Поле `items` заказа принимает список объектов `book`, `quantity`, `purchase_price`. Цена покупки хранится
  независимо от текущей цены книги.
- При изменении переданный вложенный список заменяет предыдущий целиком; `PATCH` без списка оставляет его без изменений.
- У транзакции заполните ровно одно из полей `contract` и `order`. Для смены привязки занулите старое поле тем же запросом.         