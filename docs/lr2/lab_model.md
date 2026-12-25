# Вариант 1. Список отелей

## Задание

Необходимо учитывать название отеля, владельца отеля, адрес, описание, типы номеров, стоимость, вместимость, удобства.

Функционал:

- регистрация новых пользователей;
- просмотр и резервирование номеров, пользователь может редактировать и удалять свои резервирования;
- отзывы к номерам: период проживания, текст, рейтинг (1-10), информация о комментаторе;
- администратор может заселить пользователя в отель и выселить из отеля средствами Django-admin;
- в клиентской части формируется таблица постояльцев отеля за последний месяц.

## Модель данных

```mermaid
erDiagram
    User ||--o{ Reservation : "бронирует"
    User ||--o{ Review : "пишет"
    Hotel ||--o{ RoomType : "имеет"
    RoomType ||--o{ Room : "включает"
    Room ||--o{ Reservation : ""
    Room ||--o{ Review : ""
    Hotel }o--o{ Amenity : "удобства отеля"
    RoomType }o--o{ Amenity : "удобства в номере"

    User {
        string username
        string first_name
        string last_name
        string email
        string phone
        date birth_date
        string passport
        bool is_staff
    }
    Hotel {
        string name
        string owner
        string city
        string address
        text description
        int stars
    }
    Amenity {
        string name
    }
    RoomType {
        string name
        text description
        decimal price
        int capacity
    }
    Room {
        string number
        int floor
    }
    Reservation {
        date date_from
        date date_to
        int guests_count
        string status
        datetime created_at
        datetime checked_in_at
        datetime checked_out_at
    }
    Review {
        date stay_from
        date stay_to
        text text
        int rating
        datetime created_at
    }
```

### Почему так

Сначала думал хранить цену и вместимость прямо в номере, но в реальном отеле обычно десятки одинаковых номеров одного типа («Стандарт», «Люкс» и т.д.), и цена задаётся на тип, а не на каждую комнату. Поэтому есть отдельная модель **RoomType** (тип номера с ценой, вместимостью и удобствами) и **Room** (конкретная комната с номером и этажом). Бронируется и оценивается именно конкретная комната.

**Amenity** (удобства) вынесены в отдельную таблицу и связаны многие-ко-многим и с отелем (парковка, бассейн, завтрак), и с типом номера (кондиционер, мини-бар). Так по ним удобно фильтровать.

**Reservation** хранит статус: `booked` (забронировано), `checked_in` (заселён), `checked_out` (выселен), `cancelled` (отменено). Заселение и выселение это смена статуса, плюс записывается фактическое время в `checked_in_at` и `checked_out_at`. Пользователь может менять и удалять бронь только пока она в статусе `booked`.

**User** расширяет `AbstractUser` (как в практике 2.3), добавлены телефон, дата рождения и паспорт. Права администратора определяются стандартным полем `is_staff`.

Владелец отеля хранится строкой, так как по заданию это просто атрибут отеля, отдельной логики для владельцев нет.

### Проверки

- дата выезда должна быть позже даты заезда (`Reservation.clean`);
- номер нельзя забронировать на даты, которые пересекаются с другой активной бронью (метод `Room.is_free`);
- нельзя бронировать на прошедшую дату и указать гостей больше, чем вместимость номера (`ReservationForm`);
- рейтинг отзыва от 1 до 10 через `MinValueValidator` и `MaxValueValidator`.

Проверка пересечения дат:

```python
def is_free(self, date_from, date_to, exclude_id=None):
    qs = self.reservations.filter(date_from__lt=date_to, date_to__gt=date_from)\
        .exclude(status=Reservation.CANCELLED)
    if exclude_id:
        qs = qs.exclude(pk=exclude_id)
    return not qs.exists()
```

`exclude_id` нужен при редактировании брони, чтобы она не конфликтовала сама с собой.

## Админка

Все модели зарегистрированы в `admin.py`. Для бронирований сделаны два действия (actions): «Заселить выбранных гостей» и «Выселить выбранных гостей».

```python
@admin.action(description='Заселить выбранных гостей')
def check_in(self, request, queryset):
    count = 0
    for r in queryset:
        if r.status == Reservation.BOOKED:
            r.status = Reservation.CHECKED_IN
            r.checked_in_at = timezone.now()
            r.save()
            count += 1
    self.message_user(request, f'Заселено: {count}')
```

Также администратор может создать бронь руками сразу со статусом «Заселён» (например, если гость пришёл без брони), тогда в `save_model` проставится время заселения.

В админке отеля типы номеров редактируются инлайном, а в админке типа номера инлайном добавляются комнаты.

![Действия в админке](img/admin_actions.png)
