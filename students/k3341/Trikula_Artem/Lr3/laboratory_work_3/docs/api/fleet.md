# Компании и флот

Компания идентифицируется числовым `company_id`, а самолёт — строковым `tail_number`. Пара `manufacturer` и `model` должна быть уникальной. Ремонт связывается с самолётом по бортовому номеру.

Пути указаны относительно `/api/airport/`. Для коллекции доступны `GET` и `POST`, для карточки — `GET`, `PUT`, `PATCH` и `DELETE`. Статусы и формат ошибок описаны в разделе [Общие правила](index.md).

| Ресурс | Коллекция | Карточка | Обязательные поля JSON для POST и PUT |
|---|---|---|---|
| Компании | `companies/` | `companies/{company_id}/` | `name`, `short_name`, `inn` |
| Аэропорты | `airports/` | `airports/{airport_id}/` | `company`, `name`, `city`, `country`, `timezone`, `latitude`, `longitude` |
| Модели самолётов | `aircraft-models/` | `aircraft-models/{model_id}/` | `manufacturer`, `model`, `aircraft_type`, `nominal_capacity`, `cruise_speed` |
| Самолёты | `aircraft/` | `aircraft/{tail_number}/` | `tail_number`, `company`, `aircraft_type`, `speed` |
| Ремонты самолётов | `aircraft-repairs/` | `aircraft-repairs/{repair_id}/` | `aircraft`, `started_at` |

??? example "POST /api/airport/companies/"

    ```json
    {
      "name": "Новая учебная компания",
      "short_name": "НУК",
      "inn": "9001000003"
    }
    ```

??? example "POST /api/airport/airports/"

    ```json
    {
      "company": 9001,
      "name": "Новый учебный аэропорт",
      "city": "Санкт-Петербург",
      "country": "Россия",
      "timezone": "Europe/Moscow",
      "latitude": "59.800000",
      "longitude": "30.260000"
    }
    ```

??? example "POST /api/airport/aircraft-models/"

    ```json
    {
      "manufacturer": "Учебный завод",
      "model": "Демо-300",
      "aircraft_type": "реактивный",
      "nominal_capacity": 12,
      "cruise_speed": 650
    }
    ```

??? example "POST /api/airport/aircraft/"

    ```json
    {
      "tail_number": "DEMO-RA-103",
      "company": 9001,
      "model": 9001,
      "capacity": 10,
      "aircraft_type": "реактивный",
      "speed": 650
    }
    ```

??? example "POST /api/airport/aircraft-repairs/"

    ```json
    {
      "aircraft": "DEMO-RA-101",
      "started_at": "2024-01-15T09:00:00+03:00"
    }
    ```

Связанные [модели](../source/models.md) и [сериализаторы](../source/serializers.md).
