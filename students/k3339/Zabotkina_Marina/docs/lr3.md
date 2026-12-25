# Лабораторная работа №3: Реализация серверной части на django rest. Документирование API

* **Выполнила:** Заботкина Марина
* **Группа:** К3339
* **Вариант:** 1 (Программная система для администратора гостиницы)

---

# Практическая работа №3.1: Запросы в Django ORM

### Задание 1. Создание объектов
Написан скрипт создания 6 автовладельцев, 6 автомобилей, водительских удостоверений и связей владения (`Ownership`):
![Результат задания 1](images/LR3/prac1.png)
![Результат задания 1](images/LR3/prac2.png)
![Результат задания 1](images/LR3/prac3.png)
![Результат задания 1](images/LR3/prac4.png)

---

### Задание 2. Фильтрация данных
Выполнены запросы: фильтрация автомобилей по марке, поиск водителей по имени, получение удостоверения по ID, выборка владельцев красных авто и владельцев с датой начала от 2010 года:
![Результат задания 2](images/LR3/prac2_1.png)
![Результат задания 2](images/LR3/prac2_2.png)
![Результат задания 2](images/LR3/prac2_3.png)
![Результат задания 2](images/LR3/prac2_3_1.png)
![Результат задания 2](images/LR3/prac2_4.png)
![Результат задания 2](images/LR3/prac2_5.png)

---

### Задание 3. Агрегация и аннотация
Выполнены аналитические выборки с использованием агрегатных функций (`Min`, `Max`), группировки (`values`, `annotate`), подсчета количества связанных объектов (`Count`) и сортировки (`order_by`, `distinct`):
![Результат задания 3](images/LR3/prac3_1.png)
![Результат задания 3](images/LR3/prac3_2.png)
![Результат задания 3](images/LR3/prac3_3.png)
![Результат задания 3](images/LR3/prac3_4.png)
![Результат задания 3](images/LR3/prac3_5.png)

---

# Практическая работа №3.2: Django REST Framework

### Задание 1. Добавление и просмотр скиллов через `APIView`
Реализованы эндпоинты просмотра списка скиллов (`GET /war/skills/`) и создания нового скилла (`POST /war/skills/create/`):
![Скиллы APIView](images/LR3/prac3.2_1.png)
![Скиллы APIView](images/LR3/prac3.2_2.png)

---

### Задание 2. Generic-классы и вложенные сериализаторы
Реализованы эндпоинты для вывода воинов с профессиями (`ListAPIView`), со скиллами, детального просмотра по ID (`RetrieveAPIView`), редактирования (`UpdateAPIView`) и удаления (`DestroyAPIView`):
![Воины Generic Views](images/LR3/prac3.2_3.png)
![Воины Generic Views](images/LR3/prac3.2_4.png)

---

# Лабораторная работа

## 1. Задание

**Цель работы:** овладеть практическими навыками реализации серверной части (backend) приложений средствами Django и Django REST Framework.

### Описание варианта ( Администратор гостиницы):
Система обеспечивает хранение сведений об имеющихся в гостинице номерах, о проживающих в гостинице клиентах и о служащих, убирающихся в номерах. Количество номеров в гостинице известно; имеются номера трех типов: одноместный, двухместный и трехместный, отличающиеся стоимостью проживания в сутки. В каждом номере есть телефон.

**Необходимые запросы:**
1. О клиентах, проживавших в заданном номере, в заданный период времени.
2. О количестве клиентов, прибывших из заданного города.
3. О том, кто из служащих убирал номер указанного клиента в заданный день недели.
4. Сколько в гостинице свободных номеров.
5. Список клиентов с указанием места жительства, которые проживали в те же дни, что и заданный клиент, в определенный период времени.

**Операции администратора:**
* Принять на работу или уволить служащего гостиницы.
* Изменить расписание работы служащего.
* Поселить или выселить клиента.

**Отчет за указанный квартал текущего года:**
* Число клиентов за указанный период в каждом номере.
* Количество номеров на каждом этаже.
* Общая сумма дохода за каждый номер.
* Суммарный доход по всей гостинице.


## 2. Схема базы данных

База данных гостиницы спроектирована в 3-й нормальной форме (3НФ) и состоит из 11 связанных сущностей:
* `country`, `city`, `document_type` — справочники стран, городов и документов;
* `room_type`, `hotel_floor`, `room` — справочники типов (1/2/3-местные), этажей и номеров;
* `client`, `stay` — анкеты постояльцев и журнал проживаний;
* `employee`, `employment`, `cleaning_schedule` — служащие гостиницы, учет периодов работы и расписание уборки этажей по дням недели.

![Физическая модель базы данных](images/LR3/models.png)


## 3. Исходный код проекта

### 3.1. Модели базы данных (`hotel_api/models.py`)

```python
from datetime import date
from django.db import models


class Country(models.Model):
    country_id = models.AutoField(primary_key=True)
    iso_code = models.CharField(max_length=2, unique=True, verbose_name="Код ISO")
    country_name = models.CharField(max_length=100, unique=True, verbose_name="Название страны")

    class Meta:
        db_table = "country"
        verbose_name = "Страна"
        verbose_name_plural = "Страны"

    def __str__(self):
        return f"{self.country_name} ({self.iso_code})"


class DocumentType(models.Model):
    doc_type_id = models.AutoField(primary_key=True)
    type_name = models.CharField(max_length=100, unique=True, verbose_name="Название документа")

    class Meta:
        db_table = "document_type"
        verbose_name = "Тип документа"
        verbose_name_plural = "Типы документов"

    def __str__(self):
        return self.type_name


class City(models.Model):
    city_id = models.AutoField(primary_key=True)
    city_name = models.CharField(max_length=100, verbose_name="Название города")
    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        db_column="country_id",
        related_name="cities",
        verbose_name="Страна",
    )

    class Meta:
        db_table = "city"
        verbose_name = "Город"
        verbose_name_plural = "Города"

    def __str__(self):
        return f"{self.city_name} ({self.country.iso_code})"


class RoomType(models.Model):
    type_id = models.AutoField(primary_key=True)
    type_name = models.CharField(max_length=50, unique=True, verbose_name="Тип номера")
    capacity = models.PositiveSmallIntegerField(verbose_name="Вместимость")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Стоимость в сутки")

    class Meta:
        db_table = "room_type"
        verbose_name = "Тип номера"
        verbose_name_plural = "Типы номеров"

    def __str__(self):
        return f"{self.type_name} ({self.price_per_day} руб./сут.)"


class HotelFloor(models.Model):
    floor_id = models.AutoField(primary_key=True)
    floor_number = models.PositiveSmallIntegerField(unique=True, verbose_name="Номер этажа")

    class Meta:
        db_table = "hotel_floor"
        verbose_name = "Этаж"
        verbose_name_plural = "Этажи"
        ordering = ["floor_number"]

    def __str__(self):
        return f"Этаж {self.floor_number}"


class Room(models.Model):
    room_id = models.AutoField(primary_key=True)
    room_number = models.CharField(max_length=10, unique=True, verbose_name="Номер комнаты")
    phone_number = models.CharField(max_length=20, unique=True, verbose_name="Телефон номера")
    floor = models.ForeignKey(
        HotelFloor,
        on_delete=models.PROTECT,
        db_column="floor_id",
        related_name="rooms",
        verbose_name="Этаж",
    )
    type = models.ForeignKey(
        RoomType,
        on_delete=models.PROTECT,
        db_column="type_id",
        related_name="rooms",
        verbose_name="Тип номера",
    )

    class Meta:
        db_table = "room"
        verbose_name = "Номер"
        verbose_name_plural = "Номера"
        ordering = ["room_number"]

    @property
    def is_free(self):
        return not self.stays.filter(check_out_date__isnull=True).exists()

    def __str__(self):
        return f"№{self.room_number} ({self.type.type_name})"


class Client(models.Model):
    client_id = models.AutoField(primary_key=True)
    doc_type = models.ForeignKey(
        DocumentType,
        on_delete=models.PROTECT,
        db_column="doc_type_id",
        related_name="clients",
        verbose_name="Тип документа",
    )
    doc_series = models.CharField(max_length=20, blank=True, null=True, verbose_name="Серия документа")
    doc_number = models.CharField(max_length=30, verbose_name="Номер документа")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    middle_name = models.CharField(max_length=50, blank=True, null=True, verbose_name="Отчество")
    birth_date = models.DateField(verbose_name="Дата рождения")
    citizenship = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        db_column="citizenship_id",
        related_name="citizens",
        verbose_name="Гражданство",
    )
    city = models.ForeignKey(
        City,
        on_delete=models.PROTECT,
        db_column="city_id",
        related_name="clients",
        verbose_name="Город прибытия",
    )
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")

    class Meta:
        db_table = "client"
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.doc_number})"


class Stay(models.Model):
    stay_id = models.AutoField(primary_key=True)
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        db_column="client_id",
        related_name="stays",
        verbose_name="Клиент",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        db_column="room_id",
        related_name="stays",
        verbose_name="Выделенный номер",
    )
    check_in_date = models.DateField(verbose_name="Дата поселения")
    check_out_date = models.DateField(blank=True, null=True, verbose_name="Дата выселения")

    class Meta:
        db_table = "stay"
        verbose_name = "Проживание"
        verbose_name_plural = "Проживания"
        ordering = ["-check_in_date"]

    @property
    def total_days(self):
        end = self.check_out_date or date.today()
        return max((end - self.check_in_date).days, 1)

    @property
    def total_cost(self):
        return self.total_days * self.room.type.price_per_day

    def __str__(self):
        return f"{self.client.last_name} — комн. №{self.room.room_number} (с {self.check_in_date})"


class Employee(models.Model):
    employee_id = models.AutoField(primary_key=True)
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    middle_name = models.CharField(max_length=50, blank=True, null=True, verbose_name="Отчество")

    class Meta:
        db_table = "employee"
        verbose_name = "Служащий"
        verbose_name_plural = "Служащие"
        ordering = ["last_name", "first_name"]

    @property
    def is_employed(self):
        return self.employments.filter(dismissal_date__isnull=True).exists()

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Employment(models.Model):
    employment_id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        db_column="employee_id",
        related_name="employments",
        verbose_name="Служащий",
    )
    hire_date = models.DateField(verbose_name="Дата приема на работу")
    dismissal_date = models.DateField(blank=True, null=True, verbose_name="Дата увольнения")

    class Meta:
        db_table = "employment"
        verbose_name = "Занятость"
        verbose_name_plural = "Занятость"
        ordering = ["-hire_date"]

    def __str__(self):
        status = "работает" if not self.dismissal_date else f"уволен {self.dismissal_date}"
        return f"{self.employee} ({status})"


class CleaningSchedule(models.Model):
    DAYS = (
        (1, "Понедельник"),
        (2, "Вторник"),
        (3, "Среда"),
        (4, "Четверг"),
        (5, "Пятница"),
        (6, "Суббота"),
        (7, "Воскресенье"),
    )
    schedule_id = models.AutoField(primary_key=True)
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        db_column="employee_id",
        related_name="schedules",
        verbose_name="Служащий",
    )
    floor = models.ForeignKey(
        HotelFloor,
        on_delete=models.CASCADE,
        db_column="floor_id",
        related_name="schedules",
        verbose_name="Этаж уборки",
    )
    day_of_week = models.PositiveSmallIntegerField(choices=DAYS, verbose_name="День недели")

    class Meta:
        db_table = "cleaning_schedule"
        verbose_name = "График уборки"
        verbose_name_plural = "Графики уборки"
        constraints = [
            models.UniqueConstraint(fields=["employee", "day_of_week"], name="unique_emp_day"),
            models.UniqueConstraint(fields=["floor", "day_of_week"], name="unique_floor_day"),
        ]

    def __str__(self):
        return f"{self.get_day_of_week_display()} — Этаж {self.floor.floor_number} ({self.employee.last_name})"
```

### 3.2. Сериализаторы (`hotel_api/serializers.py`)

```python
from rest_framework import serializers
from .models import (
    City,
    CleaningSchedule,
    Client,
    Country,
    DocumentType,
    Employee,
    Employment,
    HotelFloor,
    Room,
    RoomType,
    Stay,
)


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = "__all__"


class DocumentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentType
        fields = "__all__"


class CitySerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source="country.country_name", read_only=True)

    class Meta:
        model = City
        fields = "__all__"


class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = "__all__"


class HotelFloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelFloor
        fields = "__all__"


class RoomReadSerializer(serializers.ModelSerializer):
    floor_number = serializers.IntegerField(source="floor.floor_number", read_only=True)
    type_info = RoomTypeSerializer(source="type", read_only=True)
    is_free = serializers.BooleanField(read_only=True)

    class Meta:
        model = Room
        fields = ["room_id", "room_number", "phone_number", "floor", "floor_number", "type", "type_info", "is_free"]


class RoomWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = "__all__"


class ClientReadSerializer(serializers.ModelSerializer):
    doc_type_name = serializers.CharField(source="doc_type.type_name", read_only=True)
    citizenship_name = serializers.CharField(source="citizenship.country_name", read_only=True)
    city_name = serializers.CharField(source="city.city_name", read_only=True)

    class Meta:
        model = Client
        fields = "__all__"


class ClientWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = "__all__"


class StayReadSerializer(serializers.ModelSerializer):
    client_info = ClientReadSerializer(source="client", read_only=True)
    room_info = RoomReadSerializer(source="room", read_only=True)
    total_days = serializers.IntegerField(read_only=True)
    total_cost = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Stay
        fields = "__all__"


class StayWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stay
        fields = "__all__"


class EmploymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employment
        fields = "__all__"


class EmployeeSerializer(serializers.ModelSerializer):
    is_employed = serializers.BooleanField(read_only=True)
    employments = EmploymentSerializer(many=True, read_only=True)

    class Meta:
        model = Employee
        fields = ["employee_id", "last_name", "first_name", "middle_name", "is_employed", "employments"]


class CleaningScheduleReadSerializer(serializers.ModelSerializer):
    employee_name = serializers.SerializerMethodField()
    floor_number = serializers.IntegerField(source="floor.floor_number", read_only=True)
    day_name = serializers.CharField(source="get_day_of_week_display", read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = ["schedule_id", "employee", "employee_name", "floor", "floor_number", "day_of_week", "day_name"]

    def get_employee_name(self, obj):
        return f"{obj.employee.last_name} {obj.employee.first_name}"


class CleaningScheduleWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningSchedule
        fields = "__all__"
```

### 3.3. Контроллеры (`hotel_api/views.py`)

```python
from datetime import date
from django.db.models import Count, Q
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import (
    City,
    CleaningSchedule,
    Client,
    Country,
    DocumentType,
    Employee,
    Employment,
    HotelFloor,
    Room,
    RoomType,
    Stay,
)
from .serializers import (
    CitySerializer,
    CleaningScheduleReadSerializer,
    CleaningScheduleWriteSerializer,
    ClientReadSerializer,
    ClientWriteSerializer,
    CountrySerializer,
    DocumentTypeSerializer,
    EmployeeSerializer,
    HotelFloorSerializer,
    RoomReadSerializer,
    RoomTypeSerializer,
    RoomWriteSerializer,
    StayReadSerializer,
    StayWriteSerializer,
)


class CountryListCreateView(generics.ListCreateAPIView):
    queryset = Country.objects.all()
    serializer_class = CountrySerializer


class DocumentTypeListCreateView(generics.ListCreateAPIView):
    queryset = DocumentType.objects.all()
    serializer_class = DocumentTypeSerializer


class CityListCreateView(generics.ListCreateAPIView):
    queryset = City.objects.all()
    serializer_class = CitySerializer


class RoomTypeListCreateView(generics.ListCreateAPIView):
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer


class HotelFloorListCreateView(generics.ListCreateAPIView):
    queryset = HotelFloor.objects.all()
    serializer_class = HotelFloorSerializer


class RoomListCreateView(generics.ListCreateAPIView):
    queryset = Room.objects.all()

    def get_serializer_class(self):
        return RoomReadSerializer if self.request.method == "GET" else RoomWriteSerializer


class RoomDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Room.objects.all()

    def get_serializer_class(self):
        return RoomReadSerializer if self.request.method == "GET" else RoomWriteSerializer


class ClientListCreateView(generics.ListCreateAPIView):
    queryset = Client.objects.all()

    def get_serializer_class(self):
        return ClientReadSerializer if self.request.method == "GET" else ClientWriteSerializer


class ClientDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Client.objects.all()

    def get_serializer_class(self):
        return ClientReadSerializer if self.request.method == "GET" else ClientWriteSerializer


class StayListCreateView(generics.ListCreateAPIView):
    queryset = Stay.objects.all()

    def get_serializer_class(self):
        return StayReadSerializer if self.request.method == "GET" else StayWriteSerializer


class StayDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Stay.objects.all()

    def get_serializer_class(self):
        return StayReadSerializer if self.request.method == "GET" else StayWriteSerializer


class EmployeeListCreateView(generics.ListCreateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class CleaningScheduleListCreateView(generics.ListCreateAPIView):
    queryset = CleaningSchedule.objects.all()

    def get_serializer_class(self):
        return CleaningScheduleReadSerializer if self.request.method == "GET" else CleaningScheduleWriteSerializer


class CleaningScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CleaningSchedule.objects.all()

    def get_serializer_class(self):
        return CleaningScheduleReadSerializer if self.request.method == "GET" else CleaningScheduleWriteSerializer


class HireEmployeeView(APIView):
    def post(self, request):
        emp_serializer = EmployeeSerializer(data=request.data)
        if emp_serializer.is_valid(raise_exception=True):
            employee = emp_serializer.save()
            hire_date = request.data.get("hire_date", date.today())
            Employment.objects.create(employee=employee, hire_date=hire_date)
            return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)


class DismissEmployeeView(APIView):
    def post(self, request, pk):
        try:
            employee = Employee.objects.get(pk=pk)
        except Employee.DoesNotExist:
            return Response({"error": "Служащий не найден"}, status=status.HTTP_404_NOT_FOUND)

        active_emp = employee.employments.filter(dismissal_date__isnull=True).first()
        if not active_emp:
            return Response({"error": "Служащий уже уволен"}, status=status.HTTP_400_BAD_REQUEST)

        active_emp.dismissal_date = request.data.get("dismissal_date", date.today())
        active_emp.save()
        return Response({"message": f"Служащий {employee} уволен."})


class CheckInClientView(APIView):
    def post(self, request):
        room_id = request.data.get("room")
        client_id = request.data.get("client")
        check_in_date = request.data.get("check_in_date", date.today())

        try:
            room = Room.objects.get(pk=room_id)
            client = Client.objects.get(pk=client_id)
        except (Room.DoesNotExist, Client.DoesNotExist, ValueError, TypeError):
            return Response({"error": "Номер или клиент не найдены"}, status=status.HTTP_404_NOT_FOUND)

        if not room.is_free:
            return Response({"error": f"Номер {room.room_number} сейчас занят!"}, status=status.HTTP_400_BAD_REQUEST)

        stay = Stay.objects.create(client=client, room=room, check_in_date=check_in_date)
        stay.refresh_from_db()
        return Response(StayReadSerializer(stay).data, status=status.HTTP_201_CREATED)


class CheckOutClientView(APIView):
    def post(self, request, pk):
        try:
            stay = Stay.objects.get(pk=pk)
        except Stay.DoesNotExist:
            return Response({"error": "Запись о проживании не найдена"}, status=status.HTTP_404_NOT_FOUND)

        if stay.check_out_date is not None:
            return Response({"error": "Клиент уже выселен"}, status=status.HTTP_400_BAD_REQUEST)

        stay.check_out_date = request.data.get("check_out_date", date.today())
        stay.save()
        stay.refresh_from_db()
        return Response(StayReadSerializer(stay).data)


class RoomClientsInPeriodView(APIView):
    def get(self, request, room_id):
        start_str = request.GET.get("start_date")
        end_str = request.GET.get("end_date")

        stays = Stay.objects.filter(room_id=room_id)
        if start_str and end_str:
            stays = stays.filter(
                Q(check_in_date__lte=end_str)
                & (Q(check_out_date__gte=start_str) | Q(check_out_date__isnull=True))
            )

        clients = Client.objects.filter(stays__in=stays).distinct()
        return Response(ClientReadSerializer(clients, many=True).data)


class ClientsByCityCountView(APIView):
    def get(self, request):
        city_name = request.GET.get("city", "")
        clients = Client.objects.filter(city__city_name__icontains=city_name)
        return Response(
            {
                "city_query": city_name,
                "clients_count": clients.count(),
                "clients": ClientReadSerializer(clients, many=True).data,
            }
        )


class ClientRoomCleanerView(APIView):
    def get(self, request, client_id):
        day = request.GET.get("day")
        try:
            day_int = int(day)
        except (TypeError, ValueError):
            return Response({"error": "Укажите параметр ?day=1..7"}, status=status.HTTP_400_BAD_REQUEST)
        if day_int < 1 or day_int > 7:
            return Response({"error": "Параметр day должен быть от 1 до 7"}, status=status.HTTP_400_BAD_REQUEST)

        stay = (
            Stay.objects.filter(client_id=client_id, check_out_date__isnull=True).first()
            or Stay.objects.filter(client_id=client_id).first()
        )
        if not stay:
            return Response({"error": "У клиента нет проживаний"}, status=status.HTTP_404_NOT_FOUND)

        schedule = CleaningSchedule.objects.filter(floor=stay.room.floor, day_of_week=day_int).first()
        if not schedule:
            return Response({"message": "На этот день и этаж уборщик не назначен"})

        return Response(
            {
                "client": str(stay.client),
                "room": stay.room.room_number,
                "floor": stay.room.floor.floor_number,
                "day_of_week": schedule.get_day_of_week_display(),
                "cleaner": EmployeeSerializer(schedule.employee).data,
            }
        )


class FreeRoomsCountView(APIView):
    def get(self, request):
        free_rooms = Room.objects.exclude(stays__check_out_date__isnull=True)
        return Response(
            {
                "free_rooms_count": free_rooms.count(),
                "total_rooms_count": Room.objects.count(),
                "free_rooms": RoomReadSerializer(free_rooms, many=True).data,
            }
        )


class OverlappingClientsView(APIView):
    def get(self, request, client_id):
        start_str = request.GET.get("start_date")
        end_str = request.GET.get("end_date")

        target_stays = Stay.objects.filter(client_id=client_id)
        try:
            start_dt = date.fromisoformat(start_str) if start_str else None
            end_dt = date.fromisoformat(end_str) if end_str else None
        except ValueError:
            return Response({"error": "Неверный формат даты (нужен YYYY-MM-DD)"}, status=status.HTTP_400_BAD_REQUEST)

        if start_dt and end_dt:
            target_stays = target_stays.filter(
                Q(check_in_date__lte=end_dt)
                & (Q(check_out_date__gte=start_dt) | Q(check_out_date__isnull=True))
            )

        overlapping_client_ids = set()
        for ts in target_stays:
            ts_start = max(ts.check_in_date, start_dt) if start_dt else ts.check_in_date
            ts_end = ts.check_out_date or date.today()
            if end_dt:
                ts_end = min(ts_end, end_dt)
            if ts_end < ts_start:
                continue

            overlaps = Stay.objects.exclude(client_id=client_id).filter(
                Q(check_in_date__lte=ts_end)
                & (Q(check_out_date__gte=ts_start) | Q(check_out_date__isnull=True))
            )
            overlapping_client_ids.update(overlaps.values_list("client_id", flat=True))

        clients = Client.objects.filter(client_id__in=overlapping_client_ids)
        return Response(ClientReadSerializer(clients, many=True).data)


class QuarterlyReportView(APIView):
    def get(self, request):
        today = date.today()
        try:
            year = int(request.GET.get("year", today.year))
            quarter = int(request.GET.get("quarter", (today.month - 1) // 3 + 1))
        except ValueError:
            return Response({"error": "year и quarter должны быть целыми числами"}, status=status.HTTP_400_BAD_REQUEST)

        quarter_bounds = {
            1: (date(year, 1, 1), date(year, 3, 31)),
            2: (date(year, 4, 1), date(year, 6, 30)),
            3: (date(year, 7, 1), date(year, 9, 30)),
            4: (date(year, 10, 1), date(year, 12, 31)),
        }
        if quarter not in quarter_bounds:
            return Response({"error": "Квартал должен быть от 1 до 4"}, status=status.HTTP_400_BAD_REQUEST)

        q_start, q_end = quarter_bounds[quarter]

        rooms_stats = []
        total_hotel_income = 0

        for room in Room.objects.all():
            stays = room.stays.filter(
                Q(check_in_date__lte=q_end)
                & (Q(check_out_date__gte=q_start) | Q(check_out_date__isnull=True))
            )
            clients_count = stays.values("client").distinct().count()

            room_income = 0
            for s in stays:
                eff_start = max(s.check_in_date, q_start)
                eff_end = min(s.check_out_date or min(today, q_end), q_end)
                if eff_end >= eff_start:
                    days = max((eff_end - eff_start).days, 1)
                    room_income += float(days * room.type.price_per_day)

            total_hotel_income += room_income
            rooms_stats.append(
                {
                    "room_number": room.room_number,
                    "floor": room.floor.floor_number,
                    "type": room.type.type_name,
                    "clients_count": clients_count,
                    "income": round(room_income, 2),
                }
            )

        floors_stats = list(
            HotelFloor.objects.annotate(rooms_count=Count("rooms")).values("floor_number", "rooms_count")
        )

        return Response(
            {
                "year": year,
                "quarter": quarter,
                "period": f"{q_start} — {q_end}",
                "rooms_by_floor": floors_stats,
                "rooms_report": rooms_stats,
                "total_hotel_income": round(total_hotel_income, 2),
            }
        )
```

### 3.4. Маршрутизация URL (`hotel_api/urls.py`)

```python
from django.urls import path
from . import views

urlpatterns = [
    path("countries/", views.CountryListCreateView.as_view()),
    path("document-types/", views.DocumentTypeListCreateView.as_view()),
    path("cities/", views.CityListCreateView.as_view()),
    path("room-types/", views.RoomTypeListCreateView.as_view()),
    path("floors/", views.HotelFloorListCreateView.as_view()),
    path("rooms/", views.RoomListCreateView.as_view()),
    path("rooms/<int:pk>/", views.RoomDetailView.as_view()),
    path("clients/", views.ClientListCreateView.as_view()),
    path("clients/<int:pk>/", views.ClientDetailView.as_view()),
    path("stays/", views.StayListCreateView.as_view()),
    path("stays/<int:pk>/", views.StayDetailView.as_view()),
    path("employees/", views.EmployeeListCreateView.as_view()),
    path("employees/<int:pk>/", views.EmployeeDetailView.as_view()),
    path("schedules/", views.CleaningScheduleListCreateView.as_view()),
    path("schedules/<int:pk>/", views.CleaningScheduleDetailView.as_view()),
    path("employees/hire/", views.HireEmployeeView.as_view()),
    path("employees/<int:pk>/dismiss/", views.DismissEmployeeView.as_view()),
    path("stays/check-in/", views.CheckInClientView.as_view()),
    path("stays/<int:pk>/check-out/", views.CheckOutClientView.as_view()),
    path("queries/room-clients/<int:room_id>/", views.RoomClientsInPeriodView.as_view()),
    path("queries/clients-by-city/", views.ClientsByCityCountView.as_view()),
    path("queries/client-cleaner/<int:client_id>/", views.ClientRoomCleanerView.as_view()),
    path("queries/free-rooms/", views.FreeRoomsCountView.as_view()),
    path("queries/overlapping-clients/<int:client_id>/", views.OverlappingClientsView.as_view()),
    path("reports/quarterly/", views.QuarterlyReportView.as_view()),
]
```


## 4. Спецификация API (Endpoints)

Все запросы к разделу `/api/` требуют заголовка авторизации `Authorization: Token <ваш_токен>` или активной сессии.

### 4.1. Djoser (Регистрация и токены)
* `POST /auth/users/` — регистрация нового администратора.
* `POST /auth/token/login/` — вход в систему и получение токена авторизации.
* `POST /auth/token/logout/` — выход из системы и отзыв токена.
* `GET /auth/users/me/` — профиль текущего администратора.

### 4.2. Базовые CRUD-эндпоинты
* `/api/countries/`, `/api/document-types/`, `/api/cities/`, `/api/room-types/`, `/api/floors/` — справочники системы.
* `/api/rooms/`, `/api/rooms/{id}/` — номерной фонд (15 комнат на 5 этажах).
* `/api/clients/`, `/api/clients/{id}/` — база гостей.
* `/api/stays/`, `/api/stays/{id}/` — журнал проживаний.
* `/api/employees/`, `/api/employees/{id}/` — служащие гостиницы.
* `/api/schedules/`, `/api/schedules/{id}/` — график уборки этажей по дням недели.

### 4.3. Операции администратора
* `POST /api/employees/hire/` — прием служащего на работу с фиксацией даты найма.
* `POST /api/employees/{id}/dismiss/` — увольнение служащего с фиксацией даты увольнения.
* `POST /api/stays/check-in/` — поселение клиента в номер (с проверкой, свободен ли номер).
* `POST /api/stays/{id}/check-out/` — выселение клиента с автоматическим расчетом дней и стоимости.

### 4.4. Аналитические выборки и квартальный отчет
* `GET /api/queries/room-clients/{room_id}/?start_date=...&end_date=...` — клиенты заданного номера за период.
* `GET /api/queries/clients-by-city/?city=...` — количество и список клиентов из заданного города.
* `GET /api/queries/client-cleaner/{client_id}/?day=1..7` — служащий, убирающий номер клиента в день недели.
* `GET /api/queries/free-rooms/` — подсчет свободных номеров в гостинице на текущий момент.
* `GET /api/queries/overlapping-clients/{client_id}/?start_date=...&end_date=...` — клиенты, проживавшие в те же дни.
* `GET /api/reports/quarterly/?year=...&quarter=...` — автоматический отчет за квартал (клиенты по номерам, номера по этажам, доход по каждому номеру и суммарный доход гостиницы).


## 5. Результаты тестирования

### 5.1. Документация Swagger UI
![Swagger UI](images/LR3/swagger.png)

### 5.2. Авторизация и получение токена
![Djoser Token](images/LR3/token.png)

### 5.3. Выполнение аналитических запросов
![Запросы API](images/LR3/queries_1.png)

![Запросы API](images/LR3/queries_2.png)

### 5.4. Квартальный отчет работы гостиницы
![Квартальный отчет](images/LR3/quarterly_report.png)


## 6. Вывод
В ходе лабораторной работы №3 и практических заданий 3.1 и 3.2 был полностью освоен стек Django REST Framework:
1. Изучены методы создания, сложной фильтрации, агрегации (`Min`, `Max`) и аннотации (`annotate`, `Count`) в Django ORM.
2. Освоены принципы создания сериализаторов (`ModelSerializer`), вложенных связей и построения API на базе `APIView` и Generic-классов.
3. Разработана серверная часть для администратора гостиницы по Варианту 1: спроектирована 11-табличная нормализованная база данных, реализованы CRUD-операции, бизнес-логика заселения/выселения, аналитические запросы и квартальный отчет, подключена токен-аутентификация через **Djoser** и развернута интерактивная документация **Swagger UI**.