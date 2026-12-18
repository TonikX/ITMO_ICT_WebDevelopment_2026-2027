# Продажи и услуги

Билет может быть создан без места. Если передать место при создании, оно должно быть свободным и относиться к тому же рейсу. Дальнейшее назначение или освобождение места выполняется через [специальные операции](booking.md). Количество услуги в билете ограничено полем `max_quantity` из справочника услуг.

Пути указаны относительно `/api/airport/`. Для коллекции доступны `GET` и `POST`, для карточки — `GET`, `PUT`, `PATCH` и `DELETE`. Статусы и формат ошибок описаны в разделе [Общие правила](index.md).

| Ресурс | Коллекция | Карточка | Обязательные поля JSON для POST и PUT |
|---|---|---|---|
| Пассажиры | `passengers/` | `passengers/{passenger_id}/` | `full_name`, `age` |
| Паспорта пассажиров | `passenger-passports/` | `passenger-passports/{passport_id}/` | `passenger`, `series`, `number`, `issued_on`, `issued_by` |
| Кассы | `ticket-offices/` | `ticket-offices/{office_number}/` | `office_number`, `address` |
| Заказы | `booking-orders/` | `booking-orders/{order_id}/` | `office`, `booked_at` |
| Билеты | `tickets/` | `tickets/{ticket_id}/` | `order`, `passenger_passport`, `flight`, `price` |
| Услуги | `services/` | `services/{service_id}/` | `name`, `description`, `max_quantity`, `conditions`, `base_price` |
| Услуги по билетам | `ticket-services/` | `ticket-services/{ticket_id}/{service_id}/` | `ticket`, `service`, `quantity` |

??? example "POST /api/airport/passengers/"

    ```json
    {
      "full_name": "Иван Демонстрационный",
      "age": 29
    }
    ```

??? example "POST /api/airport/passenger-passports/"

    ```json
    {
      "passenger": 9001,
      "series": "90",
      "number": "900104",
      "issued_on": "2024-01-15",
      "issued_by": "Учебный отдел"
    }
    ```

??? example "POST /api/airport/ticket-offices/"

    ```json
    {
      "office_number": "DEMO-03",
      "address": "Учебный терминал, 1"
    }
    ```

??? example "POST /api/airport/booking-orders/"

    ```json
    {
      "office": "DEMO-01",
      "booked_at": "2024-01-15T09:00:00+03:00",
      "paid_at": "2024-01-15T09:00:00+03:00",
      "payment_status": "paid"
    }
    ```

??? example "POST /api/airport/tickets/"

    ```json
    {
      "order": 9001,
      "passenger_passport": 9001,
      "flight": "DEMO-101",
      "price": "3200.00"
    }
    ```

??? example "POST /api/airport/services/"

    ```json
    {
      "name": "Дополнительный багаж",
      "description": "Одна единица багажа",
      "max_quantity": 2,
      "conditions": "До 23 кг",
      "base_price": "600.00"
    }
    ```

??? example "POST /api/airport/ticket-services/"

    ```json
    {
      "ticket": 9001,
      "service": 9002,
      "quantity": 1
    }
    ```

Связанные [модели](../source/models.md) и [сериализаторы](../source/serializers.md).
