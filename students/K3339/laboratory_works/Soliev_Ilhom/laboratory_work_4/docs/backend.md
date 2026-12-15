# Доработки сервера ЛР3

Для клиента в `laboratory_work_3/poultry_farm` внесены небольшие изменения.

## CORS

Подключён пакет `django-cors-headers`, подробности на странице [Практики 4.2 и 4.3](practice.md).

## Фильтр истории курицы

Без фильтра карточке курицы пришлось бы постранично выгружать все взвешивания и записи о яйцах фабрики. Миксин добавляет параметр `?chicken=<id>`:

```python
class ChickenFilterMixin:
    def get_queryset(self):
        queryset = super().get_queryset()
        chicken_id = _query_id(self.request, "chicken")
        if chicken_id is not None:
            queryset = queryset.filter(chicken_id=chicken_id)
        return queryset

class ChickenWeightRecordViewSet(ChickenFilterMixin, ReadWriteViewSet): ...
class ChickenCageAssignmentViewSet(ChickenFilterMixin, ReadWriteViewSet): ...
class EggProductionRecordViewSet(ChickenFilterMixin, ReadWriteViewSet): ...
```

## Фильтры списка кур

`GET /api/chickens/` принимает параметры `breed`, `workshop`, `cage` и `status` (`active` или `removed`). Цех и клетка определяются по текущему назначению. Нечисловой ID или неизвестный статус дают ответ `400`.

## Смена email

Раньше сериализатор пользователя был только для чтения. Теперь для `/auth/users/me/` используется `CurrentUserSerializer`, в котором можно изменить только email. Уникальность email проверяет модель.

```python
class CurrentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = FarmUser
        fields = ("id", "username", "email", "role", "created_at")
        read_only_fields = ("id", "username", "role", "created_at")
```

```python
DJOSER = {"SERIALIZERS": {..., "current_user": "farm.serializers.CurrentUserSerializer"}}
```

## Демо-данные

Команда `python manage.py seed_demo [--password ...] [--days 100]` заполняет пустую базу согласованным набором данных. Он учитывает правила ЛР3: у каждой занятой клетки есть закреплённый работник, назначения не пересекаются, выбывшая курица закрыта датой выбытия.
