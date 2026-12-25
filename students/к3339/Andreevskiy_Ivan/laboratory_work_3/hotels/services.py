from django.core.exceptions import ValidationError

from .models import CleaningSchedule
from .transactions import hotel_transaction


@hotel_transaction
def close_schedule_from(employee, day):
    # Будущие назначения отменяются; история до day сохраняется.
    employee.cleaning_schedules.filter(valid_from__gte=day).delete()
    for schedule in employee.cleaning_schedules.filter(
        valid_to__isnull=True
    ) | employee.cleaning_schedules.filter(valid_to__gt=day):
        schedule.valid_to = day
        schedule.save()


@hotel_transaction
def dismiss(employee, day):
    if employee.dismissed_on:
        raise ValidationError("Сотрудник уже уволен.")
    if day <= employee.hired_on:
        raise ValidationError("Дата увольнения должна быть позже даты приёма.")
    close_schedule_from(employee, day)
    employee.dismissed_on = day
    employee.save()
    return employee


@hotel_transaction
def replace_schedule(employee, effective_from, slots):
    if effective_from < employee.hired_on or (
        employee.dismissed_on and effective_from >= employee.dismissed_on
    ):
        raise ValidationError("Изменение вне периода работы сотрудника.")
    close_schedule_from(employee, effective_from)
    for slot in slots:
        CleaningSchedule.objects.create(
            employee=employee, valid_from=effective_from, valid_to=employee.dismissed_on, **slot
        )
    return employee.cleaning_schedules.all()
