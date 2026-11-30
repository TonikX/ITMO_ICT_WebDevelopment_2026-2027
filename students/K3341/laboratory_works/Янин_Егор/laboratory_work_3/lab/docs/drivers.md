# Представления водителей и справочников

```python
class DriverAPIView(generics.ListCreateAPIView):
    queryset = Driver.objects.filter(is_active=True).prefetch_related(
        DRIVER_ROUTES_PREFETCH
    )
    serializer_class = DriverSerializer
```

Возвращает активных водителей вместе с их маршрутами и позволяет создать водителя.
**Методы:** `GET`, `POST`

```python
class AllDriverAPIView(generics.ListAPIView):
    queryset = Driver.objects.all().prefetch_related(DRIVER_ROUTES_PREFETCH)
    serializer_class = AllDriverSerializer
```

Возвращает всех водителей, включая неактивных.
**Методы:** `GET`

```python
class DriverByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Driver.objects.filter(is_active=True).prefetch_related(
        DRIVER_ROUTES_PREFETCH
    )
    serializer_class = DriverSerializer
    lookup_field = 'id'
```

Позволяет получить или изменить активного водителя по идентификатору.
**Методы:** `GET`, `PUT`, `PATCH`

```python
class DriverDeleteAPIView(generics.DestroyAPIView):
    queryset = Driver.objects.all()
    serializer_class = SoftDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data={}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=204)
```

Выполняет мягкое удаление записи о водителе.
**Методы:** `DELETE`

```python
class DriverClassAPIView(generics.ListCreateAPIView):
    queryset = DriverClass.objects.all()
    serializer_class = DriverClassSerializer
```

Возвращает классы водителей и позволяет добавить новый класс.
**Методы:** `GET`, `POST`

```python
class SalaryRateAPIView(generics.ListCreateAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer
```

Возвращает ставки оплаты труда и позволяет добавить новую ставку.
**Методы:** `GET`, `POST`

```python
class SalaryRateByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer
    lookup_field = 'id'
```

Позволяет получить, изменить или физически удалить ставку оплаты по идентификатору.
**Методы:** `GET`, `PUT`, `PATCH`, `DELETE`
