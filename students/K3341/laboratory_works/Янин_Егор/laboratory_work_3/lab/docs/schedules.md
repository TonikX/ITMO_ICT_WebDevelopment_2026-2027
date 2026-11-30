# Представления графика работы

```python
class WorkScheduleAPIView(generics.ListCreateAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
```

Возвращает все записи графика и создает новую запись с применением транзакции.
**Методы:** `GET`, `POST`

```python
class WorkScheduleByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer
    lookup_field = 'id'
```

Позволяет получить, изменить или удалить запись графика по идентификатору.
**Методы:** `GET`, `PUT`, `PATCH`, `DELETE`
