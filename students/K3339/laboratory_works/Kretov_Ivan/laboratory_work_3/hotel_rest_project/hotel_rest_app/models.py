from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone
from django.db import models, transaction

# Create your models here.
class Floor(models.Model):
    floor_number = models.PositiveSmallIntegerField()

    def __str__(self):
        return f"Floor {self.floor_number}"


class RoomType(models.Model):
    type_name     = models.CharField(max_length=18)
    capacity      = models.PositiveSmallIntegerField()
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"RoomType {self.type_name}"


class Room(models.Model):
    floor_id    = models.ForeignKey(Floor, on_delete=models.CASCADE)
    type_id     = models.ForeignKey(RoomType, on_delete=models.CASCADE)
    room_number = models.PositiveSmallIntegerField()
    phone       = models.CharField(max_length=12)

    def __str__(self):
        return f"Room {self.room_number}"


class Guest(models.Model):
    passport = models.CharField(
        max_length=10,
        validators=[RegexValidator(r"\A[0-9]{10}\Z")],
    )
    first_name  = models.CharField(max_length=18)
    middle_name = models.CharField(max_length=18)
    last_name   = models.CharField(max_length=18)
    city        = models.CharField(max_length=18)

    def __str__(self):
        return f"Guest {self.first_name} {self.middle_name} {self.last_name}"


class Stay(models.Model):
    guest_id       = models.ForeignKey(Guest, on_delete=models.CASCADE)
    room_id        = models.ForeignKey(Room, on_delete=models.CASCADE)
    charge_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    check_in_date  = models.DateField()
    check_out_date = models.DateField()

    def clean(self):
        if not self.check_in_date or not self.check_out_date:
            return

        if self.check_out_date <= self.check_in_date:
            if self.pk and self.check_out_date == self.check_in_date == timezone.localdate():
                if Stay.objects.filter(pk=self.pk, check_in_date=self.check_in_date,
                                       room_id=self.room_id_id, guest_id=self.guest_id_id).exists():
                    return
            raise ValidationError("Дата выезда должна быть позже даты заезда")

        stays = Stay.objects.filter(
            room_id=self.room_id_id,
            check_in_date__lt=self.check_out_date,
            check_out_date__gt=self.check_in_date,
        ).filter(check_out_date__gt=models.F("check_in_date")).exclude(pk=self.pk)
        if stays.exists():
            raise ValidationError("Номер занят в выбранные даты")

    @transaction.atomic
    def save(self, *args, **kwargs):
        self.clean()
        previous = None
        if not self._state.adding:
            previous = Stay.objects.get(pk=self.pk)
        if not previous or previous.room_id_id != self.room_id_id:
            self.charge_per_day = self.room_id.type_id.price_per_day
        super().save(*args, **kwargs)

        nights = (self.check_out_date - self.check_in_date).days
        amount = self.charge_per_day * nights
        if not previous:
            Charge.objects.create(stay_id=self, charge_date=self.check_in_date, amount=amount)
            return

        old_nights = (previous.check_out_date - previous.check_in_date).days
        charge = self.charge_set.filter(
            charge_date=previous.check_in_date,
            amount=previous.charge_per_day * old_nights,
        ).order_by("id").first()
        if charge:
            charge.charge_date = self.check_in_date
            charge.amount = amount
            charge.save()


class Charge(models.Model):
    stay_id     = models.ForeignKey(Stay, on_delete=models.CASCADE)
    charge_date = models.DateField()
    amount      = models.DecimalField(max_digits=10, decimal_places=2)


class Employee(models.Model):
    first_name  = models.CharField(max_length=18)
    middle_name = models.CharField(max_length=18)
    last_name   = models.CharField(max_length=18)
    hire_date   = models.DateField()
    fire_date   = models.DateField(null=True, blank=True)
    status      = models.CharField(max_length=18)

    def __str__(self):
        return f"Employee {self.first_name} {self.middle_name} {self.last_name}"


class CleaningSchedule(models.Model):
    employee_id = models.ForeignKey(Employee, on_delete=models.CASCADE)
    floor_id    = models.ForeignKey(Floor, on_delete=models.CASCADE)
    day_of_week = models.CharField(max_length=18)
    valid_from  = models.DateField()
    valid_to    = models.DateField(null=True)


class CleaningLog(models.Model):
    schedule_id   = models.ForeignKey(CleaningSchedule, on_delete=models.CASCADE)
    room_id       = models.ForeignKey(Room, on_delete=models.CASCADE)
    employee_id   = models.ForeignKey(Employee, on_delete=models.CASCADE)
    cleaning_date = models.DateField()
    status        = models.CharField(max_length=18)
    notes         = models.CharField(max_length=240, null=True)