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
    passport    = models.CharField(max_length=10)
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

    @transaction.atomic
    def save(self, *args, **kwargs):
        is_new = self._state.adding
        if self.room_id:
            self.charge_per_day = self.room_id.type_id.price_per_day
        super().save(*args, **kwargs)

        if is_new:
            nights = (self.check_out_date - self.check_in_date).days
            Charge.objects.create(
                stay_id=self,
                charge_date=self.check_in_date,
                amount=self.charge_per_day * nights,
            )


class Charge(models.Model):
    stay_id     = models.ForeignKey(Stay, on_delete=models.CASCADE)
    charge_date = models.DateField()
    amount      = models.DecimalField(max_digits=10, decimal_places=2)


class Employee(models.Model):
    first_name  = models.CharField(max_length=18)
    middle_name = models.CharField(max_length=18)
    last_name   = models.CharField(max_length=18)
    hire_date   = models.DateField()
    fire_date   = models.DateField(null=True)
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