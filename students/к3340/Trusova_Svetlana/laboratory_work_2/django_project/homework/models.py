from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class SchoolClass(models.Model):
    name = models.CharField("класс", max_length=30, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "класс"
        verbose_name_plural = "классы"

    def __str__(self):
        return self.name


class User(AbstractUser):
    school_class = models.ForeignKey(
        SchoolClass, verbose_name="класс", related_name="students",
        null=True, blank=True, on_delete=models.PROTECT,
    )

    @property
    def display_name(self):
        return self.get_full_name() or self.username


class Subject(models.Model):
    name = models.CharField("название", max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "предмет"
        verbose_name_plural = "предметы"

    def __str__(self):
        return self.name


class Assignment(models.Model):
    title = models.CharField("название", max_length=150)
    school_class = models.ForeignKey(
        SchoolClass, verbose_name="класс", related_name="assignments",
        on_delete=models.PROTECT,
    )
    subject = models.ForeignKey(
        Subject, verbose_name="предмет", related_name="assignments",
        on_delete=models.PROTECT,
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="преподаватель", related_name="assignments",
        limit_choices_to={"is_staff": True}, on_delete=models.PROTECT,
    )
    issued_on = models.DateField("дата выдачи")
    due_on = models.DateField("срок сдачи")
    description = models.TextField("текст задания")
    penalties = models.TextField("штрафы", blank=True)

    class Meta:
        ordering = ["due_on", "pk"]
        verbose_name = "домашнее задание"
        verbose_name_plural = "домашние задания"
        constraints = [
            models.CheckConstraint(
                check=Q(due_on__gte=F("issued_on")), name="homework_valid_period",
            ),
        ]
        indexes = [models.Index(fields=["school_class", "due_on"])]

    def clean(self):
        super().clean()
        if self.issued_on and self.due_on and self.due_on < self.issued_on:
            raise ValidationError({"due_on": "Срок сдачи не может быть раньше даты выдачи."})

    @property
    def accepts_submissions(self):
        return self.issued_on <= timezone.localdate()

    def __str__(self):
        return self.title


class Submission(models.Model):
    class Grade(models.IntegerChoices):
        FAIL = 2, "2"
        PASS = 3, "3"
        GOOD = 4, "4"
        EXCELLENT = 5, "5"

    assignment = models.ForeignKey(
        Assignment, verbose_name="задание", related_name="submissions",
        on_delete=models.CASCADE,
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="ученик", related_name="submissions",
        limit_choices_to={"is_staff": False, "school_class__isnull": False},
        on_delete=models.CASCADE,
    )
    answer = models.TextField("ответ", max_length=10000)
    submitted_at = models.DateTimeField("дата сдачи", auto_now_add=True)
    grade = models.PositiveSmallIntegerField(
        "оценка", choices=Grade.choices, null=True, blank=True,
    )

    class Meta:
        ordering = ["-submitted_at", "-pk"]
        verbose_name = "ответ ученика"
        verbose_name_plural = "ответы учеников"
        constraints = [
            models.UniqueConstraint(fields=["assignment", "student"], name="homework_one_answer"),
            models.CheckConstraint(
                check=Q(grade__isnull=True) | Q(grade__in=[2, 3, 4, 5]),
                name="homework_grade_range",
            ),
        ]

    def clean(self):
        super().clean()
        if self.assignment_id and self.student_id:
            if self.student.school_class_id != self.assignment.school_class_id:
                raise ValidationError({"student": "Ученик должен быть из класса задания."})

    @property
    def late(self):
        return timezone.localdate(self.submitted_at) > self.assignment.due_on

    def __str__(self):
        return f"{self.assignment} — {self.student.display_name}"
