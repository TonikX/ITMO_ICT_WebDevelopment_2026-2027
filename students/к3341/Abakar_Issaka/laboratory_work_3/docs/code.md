# Важные фрагменты кода

## Модели

### Проверка дат проживания на уровне базы данных (`hotel/models.py`)

```python
class Stay(models.Model):
    """Проживание клиента в номере (заселение и выселение)"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='stays')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='stays')
    check_in = models.DateField('Дата заселения')
    check_out = models.DateField('Дата выселения', null=True, blank=True)

    class Meta:
        ordering = ['-check_in']
        constraints = [
            models.CheckConstraint(
                condition=Q(check_out__isnull=True) | Q(check_out__gte=F('check_in')),
                name='stay_checkout_after_checkin',
            ),
        ]
```

`check_out` может быть пустым: тогда клиент ещё проживает в номере.

### Ограничение графика уборки

```python
class Meta:
    constraints = [
        # один сотрудник — один этаж в конкретный день недели
        models.UniqueConstraint(fields=['employee', 'weekday'], name='one_floor_per_day'),
    ]
```

## Сериализаторы (`hotel/serializers.py`)

### Бизнес-правила проживания

```python
def validate(self, attrs):
    # при частичном обновлении (PATCH) недостающие значения берём из объекта
    inst = self.instance
    client = attrs.get('client', getattr(inst, 'client', None))
    room = attrs.get('room', getattr(inst, 'room', None))
    check_in = attrs.get('check_in', getattr(inst, 'check_in', None))
    check_out = attrs.get('check_out', getattr(inst, 'check_out', None))

    # 1. выселение не раньше заселения
    if check_out and check_out < check_in:
        raise serializers.ValidationError(
            {'check_out': 'Дата выселения не может быть раньше даты заселения.'})

    # 2. находим проживания, пересекающиеся по датам с этим
    overlapping = Stay.objects.filter(
        Q(check_out__isnull=True) | Q(check_out__gte=check_in))
    if check_out:
        overlapping = overlapping.filter(check_in__lte=check_out)
    if inst:
        overlapping = overlapping.exclude(pk=inst.pk)

    # 3. клиент не может жить в двух номерах одновременно
    if overlapping.filter(client=client).exists():
        raise serializers.ValidationError(
            'Клиент уже проживает в гостинице в этот период.')

    # 4. в номере не больше мест, чем у его типа
    if overlapping.filter(room=room).count() >= room.room_type.places:
        raise serializers.ValidationError(
            'В этом номере нет свободных мест в указанный период.')

    return attrs
```

### Вложенные сериализаторы

Один-ко-многим (этаж и его номера):

```python
class FloorDetailSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta:
        model = Floor
        fields = '__all__'
```

Многие-ко-многим (клиент и его номера через проживания):

```python
class StayWithRoomSerializer(serializers.ModelSerializer):
    room = RoomDetailSerializer(read_only=True)

    class Meta:
        model = Stay
        fields = ['id', 'room', 'check_in', 'check_out']


class ClientDetailSerializer(serializers.ModelSerializer):
    stays = StayWithRoomSerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = '__all__'
```

Параметр `many=True` означает, что в поле находится список объектов; `read_only=True` — вложенные данные только выводятся.

## Представления (`hotel/views.py`)

### Вложенный сериализатор только для просмотра одного объекта

```python
class DetailSerializerMixin:
    """Для просмотра одного объекта (retrieve) используем вложенный сериализатор"""
    detail_serializer_class = None

    def get_serializer_class(self):
        if self.action == 'retrieve' and self.detail_serializer_class:
            return self.detail_serializer_class
        return super().get_serializer_class()
```

### Операция: изменение графика уборки

```python
@action(detail=True, methods=['post'], url_path='set-schedule')
def set_schedule(self, request, pk=None):
    employee = self.get_object()
    if employee.fired_at:
        raise ValidationError('Уволенному сотруднику нельзя назначить уборку.')
    weekday = parse_int(request.data.get('weekday'), 'weekday')
    if not 0 <= weekday <= 6:
        raise ValidationError({'weekday': 'День недели от 0 (пн) до 6 (вс).'})
    floor = get_object_or_404(
        Floor, pk=parse_int(request.data.get('floor'), 'floor'))

    # в разные дни сотрудник убирает разные этажи
    if employee.schedule.filter(floor=floor).exclude(weekday=weekday).exists():
        raise ValidationError(
            'Этот этаж уже закреплён за сотрудником в другой день недели.')

    # один день недели: одна запись (создаём или меняем этаж)
    item, created = CleaningSchedule.objects.update_or_create(
        employee=employee, weekday=weekday, defaults={'floor': floor})
    return Response(
        CleaningScheduleSerializer(item).data,
        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
```

### Операция: увольнение сотрудника

```python
@action(detail=True, methods=['post'])
def fire(self, request, pk=None):
    employee = self.get_object()
    if employee.fired_at:
        raise ValidationError('Сотрудник уже уволен.')
    value = request.data.get('fired_at')
    day = parse_date(value, 'fired_at') if value else date.today()
    if day < employee.hired_at:
        raise ValidationError(
            {'fired_at': 'Дата увольнения не может быть раньше даты приёма.'})
    employee.fired_at = day
    employee.save()
    employee.schedule.all().delete()  # уволенный больше не убирает этажи
    return Response(EmployeeSerializer(employee).data)
```

## Аналитика (`hotel/analytics.py`)

### Пересечение проживаний с периодом

Основа большинства запросов: проживание попадает в период, если оно началось не позже конца периода и ещё не закончилось к его началу (пустой `check_out` означает, что клиент ещё живёт).

```python
def stays_overlapping(start, end, qs=None):
    """Проживания, которые пересекаются с периодом [start, end]."""
    qs = Stay.objects.all() if qs is None else qs
    qs = qs.filter(Q(check_out__isnull=True) | Q(check_out__gte=start))
    return qs.filter(check_in__lte=end)
```

### Свободные номера

```python
busy = stays_overlapping(day, day).values_list('room_id', flat=True)
free = Room.objects.exclude(id__in=busy).select_related('floor', 'room_type')
```

### Подсчёт ночей и дохода для квартального отчёта

```python
def nights_in_period(stay, start, end, today):
    """Сколько ночей проживание попадает в период. День выселения не оплачивается.
    Если клиент ещё живёт (check_out пустой), считаем до сегодняшнего дня."""
    stay_end = stay.check_out or today
    lo = max(stay.check_in, start)
    hi = min(stay_end, end + timedelta(days=1))
    return max((hi - lo).days, 0)
```

```python
for s in stays:
    item = per_room[s.room_id]
    nights = nights_in_period(s, start, end, today)
    item['clients'].add(s.client_id)
    item['nights'] += nights
    item['income'] += nights * s.room.room_type.price_per_day
```

## Права доступа (`hotel/permissions.py`)

```python
class IsStaffOrReadOnly(BasePermission):
    """Читать (GET) могут все вошедшие пользователи, изменять только сотрудники гостиницы"""

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return request.method in SAFE_METHODS or request.user.is_staff
```

## Настройки (`config/settings.py`)

### Подключение приложений

```python
INSTALLED_APPS = [
    # ... стандартные приложения Django ...
    'rest_framework',
    'rest_framework.authtoken',
    'djoser',
    'corsheaders',
    'hotel',
]
```

### DRF, Djoser и CORS

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'hotel.permissions.IsStaffOrReadOnly',
    ],
}

DJOSER = {
    'LOGIN_FIELD': 'username',
    'USER_CREATE_PASSWORD_RETYPE': False,
    'SEND_ACTIVATION_EMAIL': False,
}

CORS_ALLOWED_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
]
```

`CorsMiddleware` стоит первым в списке `MIDDLEWARE`.

### Адреса проекта (`config/urls.py`)

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('hotel.urls')),
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.authtoken')),
]
```
