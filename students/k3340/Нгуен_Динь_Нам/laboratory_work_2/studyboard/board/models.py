from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils import timezone

class Subject(models.Model):
    name = models.CharField(
        "Название",
        max_length=120,
        unique=True,
    )
    description = models.TextField(
        "Описание",
        blank=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"

    def __str__(self):
        return self.name

class Assignment(models.Model):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="assignments",
        verbose_name="Предмет",
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assignments",
        limit_choices_to={"is_staff": True},
        verbose_name="Преподаватель",
    )
    title = models.CharField(
        "Название задания",
        max_length=180,
    )
    issued_at = models.DateTimeField(
        "Дата выдачи",
        default=timezone.now,
    )
    deadline = models.DateTimeField(
        "Срок сдачи",
    )
    description = models.TextField(
        "Текст задания",
    )
    penalty_info = models.TextField(
        "Информация о штрафах",
        default="Штрафы не предусмотрены.",
    )

    class Meta:
        ordering = ["deadline", "pk"]
        verbose_name = "Задание"
        verbose_name_plural = "Задания"

        constraints = [
            models.CheckConstraint(
                check=models.Q(
                    deadline__gt=models.F("issued_at")
                ),
                name="assignment_valid_period",
            ),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()

        if (
            self.issued_at
            and self.deadline
            and self.deadline <= self.issued_at
        ):
            raise ValidationError({
                "deadline": (
                    "Срок сдачи должен быть позже даты выдачи."
                ),
            })

        if self.teacher_id and not self.teacher.is_staff:
            raise ValidationError({
                "teacher": (
                    "Преподавателем должен быть сотрудник "
                    "(is_staff)."
                ),
            })

    @property
    def is_overdue(self):
        return self.deadline < timezone.now()

class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="submissions",
        verbose_name="Задание",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submissions",
        limit_choices_to={"is_staff": False},
        verbose_name="Ученик",
    )
    answer = models.TextField(
        "Текст ответа",
    )
    submitted_at = models.DateTimeField(
        "Время сдачи",
        default=timezone.now,
        editable=False,
    )
    grade = models.PositiveSmallIntegerField(
        "Оценка (0–10)",
        null=True,
        blank=True,
        validators=[MaxValueValidator(10)],
    )
    feedback = models.TextField(
        "Комментарий преподавателя",
        blank=True,
    )
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="graded_submissions",
        verbose_name="Проверил",
    )
    graded_at = models.DateTimeField(
        "Время проверки",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-submitted_at", "-pk"]
        verbose_name = "Сданная работа"
        verbose_name_plural = "Сданные работы"

        constraints = [
            models.UniqueConstraint(
                fields=["assignment", "student"],
                name="one_submission_per_student_assignment",
            ),
            models.CheckConstraint(
                check=(
                    models.Q(grade__isnull=True)
                    | models.Q(grade__gte=0, grade__lte=10)
                ),
                name="submission_grade_range",
            ),
        ]

    def __str__(self):
        student_name = (
            self.student.get_full_name()
            or self.student.username
        )
        return f"{student_name} — {self.assignment.title}"

    def clean(self):
        super().clean()

        if self.student_id and self.student.is_staff:
            raise ValidationError({
                "student": (
                    "Работу сдаёт ученик, а не преподаватель."
                ),
            })

        if not self.answer.strip():
            raise ValidationError({
                "answer": "Введите непустой текст ответа.",
            })

    @property
    def is_late(self):
        return self.submitted_at > self.assignment.deadline