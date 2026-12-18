# Маршруты и рейсы

Карточка `GET routes/{route_id}/` включает массив `allowed_models` с полными записями моделей. Карточка `GET flights/{flight_number}/` включает `stops` по порядку остановок и `seats` по ряду и обозначению. Изменяйте эти связи через соответствующие коллекции. Обновление места, привязанного к билету, не может перевести его в состояние, отличное от `occupied`.

Пути указаны относительно `/api/airport/`. Для коллекции доступны `GET` и `POST`, для карточки — `GET`, `PUT`, `PATCH` и `DELETE`. Статусы и формат ошибок описаны в разделе [Общие правила](index.md).

| Ресурс | Коллекция | Карточка | Обязательные поля JSON для POST и PUT |
|---|---|---|---|
| Маршруты | `routes/` | `routes/{route_id}/` | `origin`, `destination`, `departure_time`, `arrival_time`, `valid_from` |
| Допустимые модели маршрута | `route-aircraft-models/` | `route-aircraft-models/{route_id}/{model_id}/` | `route`, `model` |
| Рейсы | `flights/` | `flights/{flight_number}/` | `flight_number`, `route`, `company`, `planned_departure`, `planned_arrival` |
| Остановки рейса | `flight-stops/` | `flight-stops/{flight_id}/{stop_number}/` | `flight`, `stop_number`, `airport`, `arrived_at`, `departed_at` |
| Места рейса | `flight-seats/` | `flight-seats/{seat_id}/` | `flight`, `seat_class`, `row`, `label`, `base_price` |

??? example "POST /api/airport/routes/"

    ```json
    {
      "origin": 9001,
      "destination": 9002,
      "departure_time": "09:00:00",
      "arrival_time": "11:00:00",
      "valid_from": "2024-01-15"
    }
    ```

??? example "POST /api/airport/route-aircraft-models/"

    ```json
    {
      "route": 9001,
      "model": 9002
    }
    ```

??? example "POST /api/airport/flights/"

    ```json
    {
      "flight_number": "DEMO-103",
      "route": 9001,
      "aircraft": "DEMO-RA-101",
      "company": 9001,
      "crew": 9001,
      "planned_departure": "2024-01-15T09:00:00+03:00",
      "planned_arrival": "2024-01-15T11:00:00+03:00"
    }
    ```

??? example "POST /api/airport/flight-stops/"

    ```json
    {
      "flight": "DEMO-101",
      "stop_number": 2,
      "airport": 9003,
      "arrived_at": "2024-01-15T09:40:00+03:00",
      "departed_at": "2024-01-15T09:55:00+03:00"
    }
    ```

??? example "POST /api/airport/flight-seats/"

    ```json
    {
      "flight": "DEMO-101",
      "seat_class": "economy",
      "row": 1,
      "label": "1D",
      "base_price": "3200.00"
    }
    ```

Связанные [модели](../source/models.md) и [сериализаторы](../source/serializers.md).
