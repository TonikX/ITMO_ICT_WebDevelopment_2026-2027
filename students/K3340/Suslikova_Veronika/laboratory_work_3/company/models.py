from decimal import Decimal
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.conf import settings
from django.utils import timezone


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


def _years_after(value, years):
    try:
        return value.replace(year=value.year + years)
    except ValueError:
        return value.replace(year=value.year + years, day=28)


def _validate_date_window(value, start, years, field_name):
    if value and start and not start < value < _years_after(start, years):
        raise ValidationError(
            {
                field_name: (
                    f"Дата должна быть позже {start:%d.%m.%Y} "
                    f"и раньше чем через {years} лет."
                )
            }
        )


def _validate_recent_start(value, years, field_name):
    today = timezone.localdate()
    if value and not today <= value < _years_after(today, years):
        raise ValidationError(
            {
                field_name: (
                    f"Дата должна быть от {today:%d.%m.%Y} "
                    f"до {years} лет вперед."
                )
            }
        )


class Customer(models.Model):
    class Type(models.TextChoices):
        INDIVIDUAL = "individual", "Физическое лицо"
        ORGANIZATION = "organization", "Организация"

    customer_type = models.CharField(
        "Тип заказчика",
        max_length=20,
        choices=Type.choices,
        default=Type.INDIVIDUAL,
    )
    organization_name = models.CharField(
        "Название организации",
        max_length=80,
        blank=True,
    )
    organization_address = models.CharField(
        "Адрес организации",
        max_length=80,
        blank=True,
    )
    contact_name = models.CharField("ФИО контактного лица", max_length=80)
    phone = models.CharField(
        "Телефон",
        max_length=24,
        validators=[
            RegexValidator(
                regex=r"^\+\d{1,3}\s\(\d{1,4}\)\s\d{3}-\d{2}-\d{2}$",
                message="Формат телефона: +код (код региона) XXX-XX-XX.",
            )
        ],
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
        if self.customer_type == self.Type.ORGANIZATION and not (
            self.organization_name and self.organization_address
        ):
            raise ValidationError(
                {
                    "organization_name": "Для организации укажите название.",
                    "organization_address": "Для организации укажите адрес.",
                }
            )

    def __str__(self):
        return self.organization_name or self.contact_name


class Department(models.Model):
    name = models.CharField("Название отдела", max_length=100, unique=True)
    phone = models.CharField(
        "Телефон отдела",
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$",
                message="Формат телефона: +7 (XXX) XXX-XX-XX.",
            )
        ],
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


class Position(models.Model):
    title = models.CharField("Название должности", max_length=80, unique=True)
    salary = models.PositiveIntegerField(
        "Оклад",
        validators=(MinValueValidator(10001), MaxValueValidator(999999)),
    )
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
    employment_type = models.CharField(
        "Тип занятости",
        max_length=30,
        choices=EmploymentType.choices,
    )
    start_date = models.DateField(
        "Дата начала работы",
        default=timezone.localdate,
    )
    end_date = models.DateField("Дата окончания работы", blank=True, null=True)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="employees",
        verbose_name="Отдел",
    )
    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name="employees",
        verbose_name="Должность",
    )

    class Meta:
        ordering = ("full_name", "department__name", "position__title")
        verbose_name = "сотрудник в отделе"
        verbose_name_plural = "сотрудники в отделах"

    def clean(self):
        super().clean()
        today = timezone.localdate()
        if self.start_date and not today <= self.start_date < today + timedelta(days=14):
            raise ValidationError(
                {"start_date": "Дата начала должна быть в ближайшие 14 дней."}
            )
        if self.end_date:
            _validate_date_window(self.end_date, self.start_date, 15, "end_date")

    def __str__(self):
        return f"{self.full_name} — {self.position} ({self.department})"


class Project(models.Model):
    name = models.CharField("Название проекта", max_length=200)
    status = models.CharField(
        "Статус проекта",
        max_length=18,
        choices=ProjectStatus.choices,
        default=ProjectStatus.IN_PROGRESS,
    )
    start_date = models.DateField("Дата начала", default=timezone.localdate)
    expected_end_date = models.DateField("Ожидаемая дата окончания")
    actual_end_date = models.DateField(
        "Фактическая дата окончания",
        blank=True,
        null=True,
    )
    failure_reason = models.CharField(
        "Причина невыполнения или отставания",
        max_length=500,
        blank=True,
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="projects",
        verbose_name="Заказчик",
    )

    class Meta:
        ordering = ("-start_date", "name")
        verbose_name = "проект"
        verbose_name_plural = "проекты"

    def clean(self):
        super().clean()
        _validate_recent_start(self.start_date, 2, "start_date")
        _validate_date_window(
            self.expected_end_date,
            self.start_date,
            15,
            "expected_end_date",
        )
        if self.actual_end_date:
            _validate_date_window(
                self.actual_end_date,
                self.start_date,
                15,
                "actual_end_date",
            )

    def __str__(self):
        return self.name


class Task(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="tasks",
        verbose_name="Проект",
    )
    name = models.CharField("Название задания", max_length=200)
    description = models.CharField("Описание задания", max_length=2000, blank=True)
    start_date = models.DateField("Дата начала", default=timezone.localdate)
    expected_end_date = models.DateField("Ожидаемая дата окончания")
    actual_end_date = models.DateField(
        "Фактическая дата окончания",
        blank=True,
        null=True,
    )
    failure_reason = models.CharField(
        "Причина невыполнения или отставания",
        max_length=500,
        blank=True,
    )

    class Meta:
        ordering = ("project__name", "start_date", "name")
        verbose_name = "задание проекта"
        verbose_name_plural = "задания проекта"

    def clean(self):
        super().clean()
        if not self.project_id:
            return
        project_start = self.project.start_date
        _validate_date_window(
            self.expected_end_date,
            project_start,
            15,
            "expected_end_date",
        )
        _validate_date_window(
            self.expected_end_date,
            self.start_date,
            15,
            "expected_end_date",
        )
        _validate_date_window(
            self.start_date,
            project_start,
            15,
            "start_date",
        )
        _validate_recent_start(self.start_date, 2, "start_date")
        if self.actual_end_date:
            _validate_date_window(
                self.actual_end_date,
                self.start_date,
                15,
                "actual_end_date",
            )

    def __str__(self):
        return f"{self.project}: {self.name}"


class ProjectContract(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="contracts",
        verbose_name="Проект",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="project_contracts",
        verbose_name="Сотрудник",
    )
    status = models.CharField(
        "Статус договора",
        max_length=18,
        choices=ProjectStatus.choices,
        default=ProjectStatus.IN_PROGRESS,
    )
    signed_date = models.DateField("Дата заключения", default=timezone.localdate)
    completed_date = models.DateField(
        "Дата завершения",
        blank=True,
        null=True,
    )
    duties = models.CharField("Описание обязанностей", max_length=500)
    role_title = models.CharField("Название роли", max_length=80)

    class Meta:
        ordering = ("project__name", "employee__full_name")
        constraints = [
            models.UniqueConstraint(
                fields=("project", "employee"),
                name="one_project_contract_per_employee_assignment",
            )
        ]
        verbose_name = "договор сотрудника по проекту"
        verbose_name_plural = "договоры сотрудников по проектам"

    def clean(self):
        super().clean()
        if self.completed_date:
            _validate_date_window(
                self.completed_date,
                self.signed_date,
                15,
                "completed_date",
            )

    def __str__(self):
        return f"{self.role_title}: {self.employee} — {self.project}"


class TaskAssignment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="assignments",
        verbose_name="Задание",
    )
    contract = models.ForeignKey(
        ProjectContract,
        on_delete=models.CASCADE,
        related_name="task_assignments",
        verbose_name="Договор сотрудника по проекту",
    )
    status = models.CharField(
        "Статус выполнения задания",
        max_length=18,
        choices=ProjectStatus.choices,
        default=ProjectStatus.IN_PROGRESS,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("task", "contract"),
                name="one_assignment_per_task_and_contract",
            )
        ]
        verbose_name = "сотрудник в задании"
        verbose_name_plural = "сотрудники в заданиях"

    def clean(self):
        super().clean()
        if (
            self.task_id
            and self.contract_id
            and self.task.project_id != self.contract.project_id
        ):
            raise ValidationError(
                {
                    "contract": (
                        "Договор сотрудника и задание должны относиться "
                        "к одному проекту."
                    )
                }
            )

    def __str__(self):
        return f"{self.contract.employee} — {self.task}"
