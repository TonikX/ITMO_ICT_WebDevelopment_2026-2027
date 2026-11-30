# Представления маршрутов

```python
class RouteAPIView(generics.ListCreateAPIView):
    queryset = Route.objects.filter(is_active=True)
    serializer_class = RouteSerializer
```

Возвращает активные маршруты и создает новый маршрут.
**Методы:** `GET`, `POST`

```python
class AllRouteAPIView(generics.ListAPIView):
    queryset = Route.objects.all()
    serializer_class = AllRouteSerializer
```

Возвращает все маршруты, в том числе неактивные.
**Методы:** `GET`

```python
class RouteByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Route.objects.filter(is_active=True)
    serializer_class = RouteSerializer
    lookup_field = 'id'
```

Позволяет получить или изменить активный маршрут по идентификатору.
**Методы:** `GET`, `PUT`, `PATCH`

```python
class RouteDeleteAPIView(generics.DestroyAPIView):
    queryset = Route.objects.all()
    serializer_class = SoftDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data={}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=204)
```

Устанавливает `is_active=False` для выбранного маршрута вместо его удаления из базы.
**Методы:** `DELETE`
