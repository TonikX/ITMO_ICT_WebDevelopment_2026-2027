# Представления автобусов и типов автобусов

Для удаления используется мягкое удаление: поле `is_active` изменяется на `False`, а запись физически не удаляется из базы данных.

```python
class BusAPIView(generics.ListCreateAPIView):
    queryset = Bus.objects.filter(is_active=True)
    serializer_class = BusSerializer
```

Возвращает активные автобусы и создает новый автобус.
**Методы:** `GET`, `POST`

```python
class AllBusAPIView(generics.ListAPIView):
    queryset = Bus.objects.all()
    serializer_class = AllBusSerializer
```

Возвращает все автобусы, включая неактивные.
**Методы:** `GET`

```python
class BusByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Bus.objects.filter(is_active=True)
    serializer_class = BusSerializer
    lookup_field = 'id'
```

Позволяет по идентификатору получить или изменить активный автобус.
**Методы:** `GET`, `PUT`, `PATCH`

```python
class BusDeleteAPIView(generics.DestroyAPIView):
    queryset = Bus.objects.all()
    serializer_class = SoftDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data={}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=204)
```

Выполняет мягкое удаление автобуса по идентификатору.
**Методы:** `DELETE`

```python
class BusTypeAPIView(generics.ListCreateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
```

Возвращает список типов автобусов и позволяет создать новый тип.
**Методы:** `GET`, `POST`

```python
class BusTypeByIdAPIView(generics.UpdateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
    lookup_field = 'id'
```

Позволяет изменить тип автобуса по идентификатору.
**Методы:** `PUT`, `PATCH`
