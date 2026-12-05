from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Subject(models.Model):
    name = models.CharField("Название", max_length=100)

    def __str__(self):
        return self.name


class Classroom(models.Model):
    name = models.CharField("Класс", max_length=50)
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="classes"
    )

    def __str__(self):
        return self.name


class Assignment(models.Model):
    title = models.CharField("Название", max_length=200)
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, verbose_name="Предмет"
    )
    classroom = models.ForeignKey(
        Classroom, on_delete=models.CASCADE, verbose_name="Класс"
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Преподаватель"
    )
    issued_at = models.DateField("Дата выдачи")
    deadline = models.DateField("Срок сдачи")
    text = models.TextField("Текст задания")
    penalties = models.TextField("Штрафы", blank=True)

    def clean(self):
        if self.issued_at and self.deadline and self.deadline < self.issued_at:
            raise ValidationError("Срок сдачи не может быть раньше даты выдачи")

    def __str__(self):
        return self.title


class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment, on_delete=models.CASCADE, related_name="submissions"
    )
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField("Ответ")
    grade = models.PositiveSmallIntegerField(
        "Оценка",
        null=True,
        blank=True,
        validators=[MinValueValidator(2), MaxValueValidator(5)],
    )

    class Meta:
        unique_together = ["assignment", "student"]

    def __str__(self):
        return f"{self.student}: {self.assignment}"
