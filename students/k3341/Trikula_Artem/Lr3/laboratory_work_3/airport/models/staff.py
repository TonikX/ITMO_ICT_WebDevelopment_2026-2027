"""Модели сотрудников, трудоустройства, должностей и экипажей"""

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class Employee(models.Model):
    """Сотрудник с квалификацией, стажем и текущим работодателем"""

    employee_id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=180)
    age = models.PositiveIntegerField()
    education = models.TextField()
    experience_months = models.PositiveIntegerField()
    company = models.ForeignKey(
        "Company", on_delete=models.PROTECT, null=True, blank=True
    )
    selected_passport = models.ForeignKey(
        "EmployeePassport",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="selected_by",
    )

    class Meta:
        db_table = "employee"


class EmployeePassport(models.Model):
    """Паспорт сотрудника с возможной связью с записью пассажира"""

    passport_id = models.BigAutoField(primary_key=True)
    employee = models.ForeignKey(
        "Employee", on_delete=models.PROTECT, related_name="passports"
    )
    passenger = models.ForeignKey(
        "Passenger", on_delete=models.PROTECT, null=True, blank=True
    )
    series = models.CharField(max_length=20)
    number = models.CharField(max_length=30)
    issued_on = models.DateField()
    issued_by = models.CharField(max_length=200)

    class Meta:
        db_table = "employee_passport"
        constraints = [
            models.UniqueConstraint(
                fields=["passport_id", "employee"], name="employee_passport_pair"
            ),
        ]


class Employment(models.Model):
    """Период работы сотрудника в компании"""

    pk = models.CompositePrimaryKey("employee_id", "company_id", "hired_on")
    employee = models.ForeignKey("Employee", on_delete=models.PROTECT)
    company = models.ForeignKey("Company", on_delete=models.PROTECT)
    hired_on = models.DateField()
    dismissed_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "employment"
        constraints = [
            models.CheckConstraint(
                condition=Q(dismissed_on__isnull=True)
                | Q(dismissed_on__gte=F("hired_on")),
                name="employment_dates_order",
            ),
        ]


class JobPosition(models.Model):
    """Должность с требованиями к образованию и базовой ставкой"""

    position_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=120)
    description = models.TextField()
    required_education = models.TextField()
    base_rate = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )

    class Meta:
        db_table = "job_position"


class EmployeePosition(models.Model):
    """Период работы сотрудника на должности"""

    pk = models.CompositePrimaryKey("employee_id", "position_id", "started_on")
    employee = models.ForeignKey("Employee", on_delete=models.PROTECT)
    position = models.ForeignKey("JobPosition", on_delete=models.PROTECT)
    started_on = models.DateField()
    ended_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "employee_position"
        constraints = [
            models.CheckConstraint(
                condition=Q(ended_on__isnull=True) | Q(ended_on__gte=F("started_on")),
                name="position_dates_order",
            ),
        ]


class Crew(models.Model):
    """Экипаж, который может назначаться на рейсы"""

    crew_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=120)

    class Meta:
        db_table = "crew"


class CrewMember(models.Model):
    """Участие сотрудника в экипаже с указанием роли"""

    pk = models.CompositePrimaryKey("crew_id", "employee_id")
    crew = models.ForeignKey(
        "Crew", on_delete=models.PROTECT, related_name="memberships"
    )
    employee = models.ForeignKey("Employee", on_delete=models.PROTECT)
    crew_role = models.CharField(
        max_length=24,
        choices=[
            ["captain", "captain"],
            ["copilot", "copilot"],
            ["navigator", "navigator"],
            ["flight_attendant", "flight_attendant"],
        ],
    )

    class Meta:
        db_table = "crew_member"
