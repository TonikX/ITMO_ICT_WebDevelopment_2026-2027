# Лабораторная работа №3: Django REST Framework

------------------------------------------

### Описание предметной области

Компания выполняет проекты на заказ. У каждого проекта есть заказчик — физическое лицо или организация. Проект состоит из нескольких заданий (этапов). Сотрудники участвуют в проектах по договорам на выполнение проектных работ и могут назначаться на задания внутри проекта. Каждый сотрудник числится в отделе на определенной должности, причем одна запись сотрудника — это тройка «должность — ФИО — отдел», поэтому у одного человека может быть несколько таких записей.

Серверная часть реализует REST API, в котором администратор управляет всеми данными, а руководитель отдела, сотрудник и заказчик видят только то, что им положено по роли.

### Подготовка окружения

Как и в предыдущих работах, создаем виртуальное окружение и устанавливаем зависимости: Django, Django REST Framework, Djoser (регистрация и авторизация по токену), drf-spectacular (документация API) и `psycopg[binary]` для подключения к PostgreSQL.

```
python -m venv venv
venv\Scripts\activate.bat
python -m pip install django djangorestframework djoser drf-spectacular "psycopg[binary]"
django-admin startproject config .
python manage.py startapp company
```

Файлы настроек проекта лежат в папке `config`, вся логика предметной области — в приложении `company`.

### Настройка проекта

В `settings.py` подключаем приложения:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
    "djoser",
    "company",
]
```

Подключаем базу данных PostgreSQL. Параметры берутся из переменных окружения, чтобы не хранить пароль в коде:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "lab3_project_company"),
        "USER": os.environ.get("POSTGRES_USER", os.environ.get("USER", "postgres")),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
        "HOST": os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        "CONN_MAX_AGE": 60,
    }
}
```

Настраиваем DRF, документацию и Djoser. По умолчанию любой эндпоинт доступен только авторизованным пользователям:

```python
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Project Management API",
    "DESCRIPTION": "Company projects, tasks, employees, and customer access.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

DJOSER = {
    "USER_CREATE_PASSWORD_RETYPE": True,
    "SEND_ACTIVATION_EMAIL": False,
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

LANGUAGE_CODE = "ru"
TIME_ZONE = "Europe/Moscow"
```

### Модели

Все модели описаны в файле `models.py`. Для повторяющихся списков значений созданы классы `TextChoices`: статусы (проекта, договора и задания) и типы занятости:

```python
class ProjectStatus(models.TextChoices):
    COMPLETED = "completed", "Выполнен"
    IN_PROGRESS = "in_progress", "В работе"
    SUSPENDED = "suspended", "Приостановлен"
    ACCEPTED = "accepted", "Принят"
    REJECTED = "rejected", "Отклонен"


class EmploymentType(models.TextChoices):
    PRIMARY = "primary", "Основная"
    INTERNAL_PART_TIME = "internal_part_time", "Внутреннее совместительство"
    EXTERNAL_PART_TIME = "external_part_time", "Внешнее совместительство"
    CIVIL_CONTRACT = "civil_contract", "ГПХ"
```

Ограничения целостности на даты повторяются в нескольких моделях, поэтому вынесены в отдельные функции:

```python
def _years_after(value, years):
    try:
        return value.replace(year=value.year + years)
    except ValueError:
        return value.replace(year=value.year + years, day=28)


def _validate_date_window(value, start, years, field_name):
    if value and start and not start < value < _years_after(start, years):
        raise ValidationError(
            {field_name: f"Дата должна быть позже {start:%d.%m.%Y} и раньше чем через {years} лет."}
        )


def _validate_recent_start(value, years, field_name):
    today = timezone.localdate()
    if value and not today <= value < _years_after(today, years):
        raise ValidationError(
            {field_name: f"Дата должна быть от {today:%d.%m.%Y} до {years} лет вперед."}
        )
```

Нам нужны 8 моделей. Учетные записи хранятся в стандартной модели пользователя Django, на которую ссылаемся через `settings.AUTH_USER_MODEL`.

#### 1) Заказчик — `Customer`

Может быть физическим лицом или организацией; для организации обязательны название и адрес (проверяется в `clean`). Телефон проверяется регулярным выражением. Связь с учетной записью — «один к одному».

```python
class Customer(models.Model):
    class Type(models.TextChoices):
        INDIVIDUAL = "individual", "Физическое лицо"
        ORGANIZATION = "organization", "Организация"

    customer_type = models.CharField("Тип заказчика", max_length=20, choices=Type.choices, default=Type.INDIVIDUAL)
    organization_name = models.CharField("Название организации", max_length=80, blank=True)
    organization_address = models.CharField("Адрес организации", max_length=80, blank=True)
    contact_name = models.CharField("ФИО контактного лица", max_length=80)
    phone = models.CharField(
        "Телефон",
        max_length=24,
        validators=[RegexValidator(
            regex=r"^\+\d{1,3}\s\(\d{1,4}\)\s\d{3}-\d{2}-\d{2}$",
            message="Формат телефона: +код (код региона) XXX-XX-XX.",
        )],
    )
    email = models.EmailField("Почта", max_length=40, blank=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="customer_profile",
        blank=True,
        null=True,
        verbose_name="Аккаунт заказчика",
    )

    class Meta:
        ordering = ("contact_name", "pk")
        verbose_name = "заказчик"
        verbose_name_plural = "заказчики"

    def clean(self):
        super().clean()
        if self.customer_type == self.Type.ORGANIZATION:
            if not self.organization_name or not self.organization_address:
                raise ValidationError({
                    "organization_name": "Для организации укажите название.",
                    "organization_address": "Для организации укажите адрес.",
                })

    def __str__(self):
        return self.organization_name or self.contact_name
```

#### 2) Отдел — `Department`

Название уникально. Руководитель отдела — пользователь, связанный «один к одному»: один человек руководит не более чем одним отделом.

```python
class Department(models.Model):
    name = models.CharField("Название отдела", max_length=100, unique=True)
    phone = models.CharField(
        "Телефон отдела",
        max_length=20,
        validators=[RegexValidator(
            regex=r"^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$",
            message="Формат телефона: +7 (XXX) XXX-XX-XX.",
        )],
    )
    manager = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="managed_department",
        blank=True,
        null=True,
        verbose_name="Руководитель отдела",
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "отдел"
        verbose_name_plural = "отделы"

    def __str__(self):
        return self.name
```

#### 3) Должность — `Position`

Оклад ограничен диапазоном, количество ставок выбирается из списка.

```python
class Position(models.Model):
    title = models.CharField("Название должности", max_length=80, unique=True)
    salary = models.PositiveIntegerField("Оклад", validators=[MinValueValidator(10001), MaxValueValidator(999999)])
    rate = models.DecimalField(
        "Количество ставок",
        max_digits=3,
        decimal_places=2,
        choices=(
            (Decimal("1.00"), "1"),
            (Decimal("0.50"), "0.5"),
            (Decimal("0.75"), "0.75"),
            (Decimal("0.25"), "0.25"),
        ),
    )
    duties = models.CharField("Описание обязанностей", max_length=500)

    class Meta:
        ordering = ("title",)
        verbose_name = "должность"
        verbose_name_plural = "должности"

    def __str__(self):
        return self.title
```

#### 4) Сотрудник в отделе — `Employee`

Связь с пользователем здесь «многие к одному», так как у одного человека может быть несколько записей сотрудника. Отдел и должность защищены от удаления (`PROTECT`), пока на них есть записи.

```python
class Employee(models.Model):
    full_name = models.CharField("ФИО сотрудника", max_length=80)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="employee_records",
        blank=True,
        null=True,
        verbose_name="Аккаунт сотрудника",
    )
    employment_type = models.CharField("Тип занятости", max_length=30, choices=EmploymentType.choices)
    start_date = models.DateField("Дата начала работы", default=timezone.localdate)
    end_date = models.DateField("Дата окончания работы", blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="employees", verbose_name="Отдел")
    position = models.ForeignKey(Position, on_delete=models.PROTECT, related_name="employees", verbose_name="Должность")

    class Meta:
        ordering = ("full_name", "department__name", "position__title")
        verbose_name = "сотрудник в отделе"
        verbose_name_plural = "сотрудники в отделах"

    def clean(self):
        super().clean()
        today = timezone.localdate()
        if self.start_date and not today <= self.start_date < today + timedelta(days=14):
            raise ValidationError({"start_date": "Дата начала должна быть в ближайшие 14 дней."})
        if self.end_date:
            _validate_date_window(self.end_date, self.start_date, 15, "end_date")

    def __str__(self):
        return f"{self.full_name} — {self.position} ({self.department})"
```

#### 5) Проект (заказ) — `Project`

Имеет статус, даты и заказчика. Даты проверяются функциями, описанными выше.

```python
class Project(models.Model):
    name = models.CharField("Название проекта", max_length=200)
    status = models.CharField("Статус проекта", max_length=18, choices=ProjectStatus.choices, default=ProjectStatus.IN_PROGRESS)
    start_date = models.DateField("Дата начала", default=timezone.localdate)
    expected_end_date = models.DateField("Ожидаемая дата окончания")
    actual_end_date = models.DateField("Фактическая дата окончания", blank=True, null=True)
    failure_reason = models.CharField("Причина невыполнения или отставания", max_length=500, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="projects", verbose_name="Заказчик")

    class Meta:
        ordering = ("-start_date", "name")
        verbose_name = "проект"
        verbose_name_plural = "проекты"

    def clean(self):
        super().clean()
        _validate_recent_start(self.start_date, 2, "start_date")
        _validate_date_window(self.expected_end_date, self.start_date, 15, "expected_end_date")
        if self.actual_end_date:
            _validate_date_window(self.actual_end_date, self.start_date, 15, "actual_end_date")

    def __str__(self):
        return self.name
```

#### 6) Задание проекта — `Task`

Принадлежит проекту и удаляется вместе с ним. Даты задания проверяются относительно даты начала проекта. Отдельного поля статуса у задания нет — статус хранится у каждого исполнителя.

```python
class Task(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks", verbose_name="Проект")
    name = models.CharField("Название задания", max_length=200)
    description = models.CharField("Описание задания", max_length=2000, blank=True)
    start_date = models.DateField("Дата начала", default=timezone.localdate)
    expected_end_date = models.DateField("Ожидаемая дата окончания")
    actual_end_date = models.DateField("Фактическая дата окончания", blank=True, null=True)
    failure_reason = models.CharField("Причина невыполнения или отставания", max_length=500, blank=True)

    class Meta:
        ordering = ("project__name", "start_date", "name")
        verbose_name = "задание проекта"
        verbose_name_plural = "задания проекта"

    def clean(self):
        super().clean()
        if not self.project_id:
            return
        project_start = self.project.start_date
        _validate_date_window(self.expected_end_date, project_start, 15, "expected_end_date")
        _validate_date_window(self.expected_end_date, self.start_date, 15, "expected_end_date")
        _validate_date_window(self.start_date, project_start, 15, "start_date")
        _validate_recent_start(self.start_date, 2, "start_date")
        if self.actual_end_date:
            _validate_date_window(self.actual_end_date, self.start_date, 15, "actual_end_date")

    def __str__(self):
        return f"{self.project}: {self.name}"
```

#### 7) Сотрудник в проекте (договор) — `ProjectContract`

Ассоциативная сущность между сотрудником и проектом с дополнительными атрибутами. Ограничение уникальности не позволяет заключить два договора с одним сотрудником по одному проекту.

```python
class ProjectContract(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="contracts", verbose_name="Проект")
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="project_contracts", verbose_name="Сотрудник")
    status = models.CharField("Статус договора", max_length=18, choices=ProjectStatus.choices, default=ProjectStatus.IN_PROGRESS)
    signed_date = models.DateField("Дата заключения", default=timezone.localdate)
    completed_date = models.DateField("Дата завершения", blank=True, null=True)
    duties = models.CharField("Описание обязанностей", max_length=500)
    role_title = models.CharField("Название роли", max_length=80)

    class Meta:
        ordering = ("project__name", "employee__full_name")
        constraints = [
            models.UniqueConstraint(fields=("project", "employee"), name="one_project_contract_per_employee_assignment"),
        ]
        verbose_name = "договор сотрудника по проекту"
        verbose_name_plural = "договоры сотрудников по проектам"

    def clean(self):
        super().clean()
        if self.completed_date:
            _validate_date_window(self.completed_date, self.signed_date, 15, "completed_date")

    def __str__(self):
        return f"{self.role_title}: {self.employee} — {self.project}"
```

#### 8) Сотрудник в задании — `TaskAssignment`

Связывает задание и договор. В `clean` проверяется, что они относятся к одному проекту.

```python
class TaskAssignment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="assignments", verbose_name="Задание")
    contract = models.ForeignKey(
        ProjectContract,
        on_delete=models.CASCADE,
        related_name="task_assignments",
        verbose_name="Договор сотрудника по проекту",
    )
    status = models.CharField("Статус выполнения задания", max_length=18, choices=ProjectStatus.choices, default=ProjectStatus.IN_PROGRESS)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("task", "contract"), name="one_assignment_per_task_and_contract"),
        ]
        verbose_name = "сотрудник в задании"
        verbose_name_plural = "сотрудники в заданиях"

    def clean(self):
        super().clean()
        if self.task_id and self.contract_id:
            if self.task.project_id != self.contract.project_id:
                raise ValidationError({"contract": "Договор сотрудника и задание должны относиться к одному проекту."})

    def __str__(self):
        return f"{self.contract.employee} — {self.task}"
```

### Миграции

Создаем и применяем миграции:

```
python manage.py makemigrations
python manage.py migrate
```

В папке `company/migrations` появились `0001_initial.py` (таблицы предметной области) и `0002_customer_user_department_manager_employee_user.py` (связи заказчика, отдела и сотрудника с учетными записями).

### Панель администратора

Все модели зарегистрированы в `admin.py`; для каждой настроены колонки списка, а также фильтры и поиск там, где они нужны:

```python
from django.contrib import admin

from .models import (
    Customer,
    Department,
    Employee,
    Position,
    Project,
    ProjectContract,
    Task,
    TaskAssignment,
)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("contact_name", "customer_type", "organization_name", "user", "phone")
    list_filter = ("customer_type",)
    search_fields = ("contact_name", "organization_name", "email", "user__username")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "manager")
    search_fields = ("name", "manager__username")


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("title", "salary", "rate")
    search_fields = ("title",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "department", "position", "employment_type")
    list_filter = ("department", "employment_type")
    search_fields = ("full_name", "user__username")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "customer", "status", "start_date", "expected_end_date")
    list_filter = ("status", "customer")
    search_fields = ("name", "customer__contact_name", "customer__organization_name")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("name", "project", "start_date", "expected_end_date")
    list_filter = ("project",)
    search_fields = ("name", "project__name")


@admin.register(ProjectContract)
class ProjectContractAdmin(admin.ModelAdmin):
    list_display = ("role_title", "employee", "project", "status", "signed_date")
    list_filter = ("status", "project")
    search_fields = ("role_title", "employee__full_name", "project__name")


@admin.register(TaskAssignment)
class TaskAssignmentAdmin(admin.ModelAdmin):
    list_display = ("task", "contract", "status")
    list_filter = ("status",)
```

Создаем суперпользователя, запускаем сервер и заполняем базу через `/admin/`:

```
python manage.py createsuperuser
python manage.py runserver
```

![Панель администратора](images/lab3_1.png)

![Список проектов в админке](images/lab3_2.png)

### Сериализаторы

По умолчанию DRF не вызывает метод `clean` модели, и проверки дат и организации через API не работали бы. Поэтому создан базовый сериализатор, который вызывает `full_clean` и превращает ошибки Django в ошибки DRF (файл `serializers.py`):

```python
class ModelValidationSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        instance = self.instance or self.Meta.model()
        for field, value in attrs.items():
            setattr(instance, field, value)
        try:
            instance.full_clean()
        except DjangoValidationError as exc:
            if hasattr(exc, "message_dict"):
                raise serializers.ValidationError(exc.message_dict) from exc
            raise serializers.ValidationError(exc.messages) from exc
        return attrs
```

От него наследуются остальные сериализаторы. Связи выводятся дважды: идентификатор (для записи) и вложенный объект с суффиксом `_info` (только для чтения). Поля привязки к пользователю доступны только для чтения.

```python
class CustomerSerializer(ModelValidationSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Customer
        fields = "__all__"


class DepartmentSerializer(ModelValidationSerializer):
    manager = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Department
        fields = "__all__"


class PositionSerializer(ModelValidationSerializer):
    class Meta:
        model = Position
        fields = "__all__"


class EmployeeSerializer(ModelValidationSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    department_info = DepartmentSerializer(source="department", read_only=True)
    position_info = PositionSerializer(source="position", read_only=True)

    class Meta:
        model = Employee
        fields = "__all__"


class ProjectSerializer(ModelValidationSerializer):
    customer_info = CustomerSerializer(source="customer", read_only=True)

    class Meta:
        model = Project
        fields = "__all__"


class TaskSerializer(ModelValidationSerializer):
    project_info = ProjectSerializer(source="project", read_only=True)

    class Meta:
        model = Task
        fields = "__all__"


class ProjectContractSerializer(ModelValidationSerializer):
    project_info = ProjectSerializer(source="project", read_only=True)
    employee_info = EmployeeSerializer(source="employee", read_only=True)

    class Meta:
        model = ProjectContract
        fields = "__all__"


class TaskAssignmentSerializer(ModelValidationSerializer):
    task_info = TaskSerializer(source="task", read_only=True)
    contract_info = ProjectContractSerializer(source="contract", read_only=True)

    class Meta:
        model = TaskAssignment
        fields = "__all__"
```

Отдельный сериализатор позволяет сотруднику менять только статус своего задания:

```python
class TaskAssignmentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskAssignment
        fields = ("status",)
```

### Права доступа

В файле `permissions.py` описаны роли и два класса прав. Администратор — пользователь с `is_staff` или `is_superuser`, руководитель отдела — пользователь, указанный в поле `manager` отдела.

```python
def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def manages_department(user):
    return Department.objects.filter(manager=user).exists()


class ReadOnlyOrAdminPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.method in SAFE_METHODS or is_admin(request.user)
        )


class TaskAssignmentPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if is_admin(request.user) or request.method in SAFE_METHODS:
            return True
        return request.method == "PATCH"

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        if request.method in SAFE_METHODS:
            return (
                obj.contract.employee.user_id == request.user.pk
                or obj.contract.employee.department.manager_id == request.user.pk
            )
        return request.method == "PATCH" and obj.contract.employee.user_id == request.user.pk
```

`ReadOnlyOrAdminPermission` разрешает читать всем авторизованным, а изменять — только администратору. `TaskAssignmentPermission` дополнительно разрешает сотруднику `PATCH` своего назначения.

### Представления

Для каждой сущности создан `ModelViewSet` (файл `views.py`), который дает полный набор CRUD-операций. Кто что видит, определяется в `get_queryset`:

| Ресурс | Администратор | Руководитель отдела | Сотрудник | Заказчик |
| --- | --- | --- | --- | --- |
| Заказчики | все | своя запись заказчика | своя запись заказчика | своя запись |
| Отделы | все | свой отдел | нет | нет |
| Должности | все | нет | нет | нет |
| Сотрудники | все | свой отдел и свои записи | свои записи | нет |
| Проекты и задания | все | все | где участвует | свои заказы |
| Договоры и назначения | все | своего отдела и свои | свои | нет |

Записи заказчиков и отделов фильтруются по связи с пользователем, поэтому «своя запись» есть только у того, к кому она привязана.

```python
class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Customer.objects.all()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(user=self.request.user)


class DepartmentViewSet(ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Department.objects.all()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(manager=self.request.user)


class PositionViewSet(ModelViewSet):
    queryset = Position.objects.all()
    serializer_class = PositionSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Position.objects.all()
        if is_admin(self.request.user):
            return queryset
        return queryset.none()


class EmployeeViewSet(ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Employee.objects.select_related("department", "position", "user")
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(
            Q(user=self.request.user) | Q(department__manager=self.request.user)
        ).distinct()
```

Для проектов, заданий и договоров фильтрация идет по цепочкам связей, условия объединяются через `Q`, а `distinct()` убирает дубли. `select_related` уменьшает количество запросов к базе при выводе вложенных объектов.

```python
class ProjectViewSet(ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Project.objects.select_related("customer")
        user = self.request.user
        if is_admin(user) or manages_department(user):
            return queryset
        return queryset.filter(
            Q(customer__user=user) | Q(contracts__employee__user=user)
        ).distinct()


class TaskViewSet(ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Task.objects.select_related("project", "project__customer")
        user = self.request.user
        if is_admin(user) or manages_department(user):
            return queryset
        return queryset.filter(
            Q(project__customer__user=user) | Q(assignments__contract__employee__user=user)
        ).distinct()


class ProjectContractViewSet(ModelViewSet):
    queryset = ProjectContract.objects.all()
    serializer_class = ProjectContractSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = ProjectContract.objects.select_related(
            "project",
            "project__customer",
            "employee",
            "employee__department",
            "employee__position",
            "employee__user",
        )
        user = self.request.user
        if is_admin(user):
            return queryset
        return queryset.filter(
            Q(employee__user=user) | Q(employee__department__manager=user)
        ).distinct()
```

У назначений на задания сериализатор зависит от роли и метода, а `partial_update` отклоняет запрос сотрудника, если в нем есть что-то кроме `status`:

```python
class TaskAssignmentViewSet(ModelViewSet):
    queryset = TaskAssignment.objects.all()
    permission_classes = (TaskAssignmentPermission,)

    def get_queryset(self):
        queryset = TaskAssignment.objects.select_related(
            "task",
            "task__project",
            "contract",
            "contract__project",
            "contract__employee",
            "contract__employee__department",
            "contract__employee__position",
            "contract__employee__user",
        )
        user = self.request.user
        if is_admin(user):
            return queryset
        return queryset.filter(
            Q(contract__employee__user=user) | Q(contract__employee__department__manager=user)
        ).distinct()

    def get_serializer_class(self):
        if is_admin(self.request.user):
            return TaskAssignmentSerializer
        if self.request.method == "PATCH":
            return TaskAssignmentStatusSerializer
        return TaskAssignmentSerializer

    def partial_update(self, request, *args, **kwargs):
        if not is_admin(request.user) and set(request.data) != {"status"}:
            return Response(
                {"detail": "Сотрудник может изменить только поле status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().partial_update(request, *args, **kwargs)
```

### Маршруты

Маршруты ресурсов создаются роутером в `company/api_urls.py`:

```python
from rest_framework.routers import DefaultRouter

from .views import (
    CustomerViewSet,
    DepartmentViewSet,
    EmployeeViewSet,
    PositionViewSet,
    ProjectContractViewSet,
    ProjectViewSet,
    TaskAssignmentViewSet,
    TaskViewSet,
)

router = DefaultRouter()
router.register("customers", CustomerViewSet, basename="customer")
router.register("departments", DepartmentViewSet, basename="department")
router.register("positions", PositionViewSet, basename="position")
router.register("employees", EmployeeViewSet, basename="employee")
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")
router.register("project-contracts", ProjectContractViewSet, basename="project-contract")
router.register("task-assignments", TaskAssignmentViewSet, basename="task-assignment")

urlpatterns = router.urls
```

Для выхода создано представление на основе Djoser с описанием для документации (`auth_views.py`):

```python
from djoser.views import TokenDestroyView
from drf_spectacular.utils import extend_schema, extend_schema_view


@extend_schema_view(
    post=extend_schema(request=None, responses={204: None}, summary="Logout and invalidate the current token")
)
class TokenLogoutView(TokenDestroyView):
    pass
```

В главном `config/urls.py` подключаем админку, документацию, API и авторизацию:

```python
from django.contrib import admin
from django.urls import include, path
from djoser.views import TokenCreateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from company.auth_views import TokenLogoutView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/", include("company.api_urls")),
    path("auth/", include("djoser.urls")),
    path("auth/token/login/", TokenCreateView.as_view(), name="login"),
    path("auth/token/logout/", TokenLogoutView.as_view(), name="logout"),
]
```

Итоговый список эндпоинтов:

| Эндпоинт | Назначение |
| --- | --- |
| `/api/customers/` | заказчики |
| `/api/departments/` | отделы |
| `/api/positions/` | должности |
| `/api/employees/` | сотрудники |
| `/api/projects/` | проекты |
| `/api/tasks/` | задания |
| `/api/project-contracts/` | договоры сотрудников по проектам |
| `/api/task-assignments/` | назначения на задания |
| `/auth/users/`, `/auth/users/me/` | регистрация и данные пользователя |
| `/auth/users/set_password/` | смена пароля |
| `/auth/token/login/`, `/auth/token/logout/` | получение и удаление токена |

Для каждого ресурса `/api/...` доступны `GET` и `POST` по адресу списка и `GET`, `PUT`, `PATCH`, `DELETE` по адресу `/<id>/` с учетом прав.

### Документация API

Документация генерируется автоматически по коду и доступна по адресу `/api/docs/` (Swagger UI), схема — `/api/schema/`. Чтобы Swagger правильно описывал авторизацию по токену, добавлен файл `schema.py`:

```python
from drf_spectacular.extensions import OpenApiAuthenticationExtension


class TokenAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "rest_framework.authentication.TokenAuthentication"
    name = "tokenAuth"
    priority = 1

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "header",
            "name": "Authorization",
            "description": "Enter `Token <your-token>`.",
        }
```

![Swagger UI](images/lab3_3.png)

### Проверка работы

Регистрируем пользователя и получаем токен:

```http
POST /auth/users/
{"username": "worker", "password": "Str0ng-pass-123", "re_password": "Str0ng-pass-123"}

POST /auth/token/login/
{"username": "worker", "password": "Str0ng-pass-123"}
```

В ответ приходит `auth_token`, который передается в заголовке `Authorization: Token <токен>`. Новый пользователь ничего не видит, пока администратор не привяжет его в админке к сотруднику, заказчику или отделу.

![Получение токена](images/lab3_4.png)

Проверка разграничения доступа:

| Запрос | Кто | Результат |
| --- | --- | --- |
| `GET /api/projects/` | без токена | 401, учетные данные не предоставлены |
| `GET /api/positions/` | сотрудник | 200, пустой список |
| `GET /api/employees/` | заказчик | 200, пустой список |
| `POST /api/projects/` | руководитель отдела | 403 |
| `PATCH /api/task-assignments/1/` с `status` | сотрудник-исполнитель | 200, статус изменен |
| `PATCH` со `status` и `task` | сотрудник-исполнитель | 400, можно менять только `status` |
| `PATCH` чужого назначения сотрудника отдела | руководитель отдела | 403 |
| `PATCH` назначения | заказчик | 404, запись ему не видна |
| `POST /api/departments/` с телефоном `123` | администратор | 400, неверный формат телефона |

![Изменение статуса задания сотрудником](images/lab3_5.png)

![Отказ в доступе](images/lab3_6.png)

## 3. Вывод

В ходе лабораторной работы реализована серверная часть системы учета проектов на Django REST Framework с базой данных PostgreSQL: описаны модели с ограничениями целостности, сериализаторы с вложенными объектами, CRUD-эндпоинты, авторизация по токенам через Djoser, разграничение доступа по ролям и документация API.