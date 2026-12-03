from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.urls import reverse
from django.utils import timezone


class SchoolClass(models.Model):
    name = models.CharField("Класс или группа", max_length=20, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Класс"
        verbose_name_plural = "Классы"

    def __str__(self):
        return self.name


class User(AbstractUser):
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, null=True, blank=True, related_name="students", verbose_name="Класс")

    class Meta:
        ordering = ["last_name", "first_name", "username"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.last_name} {self.first_name}".strip() or self.username


class Subject(models.Model):
    name = models.CharField("Предмет", max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"

    def __str__(self):
        return self.name


class TaskQuerySet(models.QuerySet):
    def visible_to(self, user):
        if not user.is_authenticated:
            return self.none()
        if user.is_staff:
            return self
        if not user.school_class_id:
            return self.none()
        return self.filter(school_class_id=user.school_class_id, issued_at__lte=timezone.now())


class Task(models.Model):
    title = models.CharField("Название задания", max_length=160)
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="tasks", verbose_name="Предмет")
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="tasks", verbose_name="Класс")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="assigned_tasks", limit_choices_to={"is_staff": True}, verbose_name="Преподаватель")
    issued_at = models.DateTimeField("Дата выдачи", default=timezone.now)
    due_at = models.DateTimeField("Срок сдачи")
    text = models.TextField("Текст задания")
    late_penalty = models.PositiveSmallIntegerField("Снижение оценки за просрочку", default=0, validators=[MaxValueValidator(3)], help_text="От 0 до 3 баллов. Итоговая оценка не ниже 2.")
    penalty_note = models.TextField("Условия и пояснение штрафа", blank=True)
    objects = TaskQuerySet.as_manager()

    class Meta:
        ordering = ["due_at", "pk"]
        verbose_name = "Задание"
        verbose_name_plural = "Задания"
        constraints = [
            models.CheckConstraint(condition=Q(due_at__gte=F("issued_at")), name="task_deadline_after_issue"),
            models.CheckConstraint(condition=Q(late_penalty__lte=3), name="task_penalty_range"),
        ]

    def __str__(self):
        return f"{self.subject}: {self.title}"

    def get_absolute_url(self):
        return reverse("tasks:detail", args=[self.pk])

    @property
    def is_overdue(self):
        return timezone.now() > self.due_at

    def clean(self):
        super().clean()
        if self.teacher_id and not self.teacher.is_staff:
            raise ValidationError({"teacher": "Преподавателем должен быть сотрудник."})
        if self.pk and self.submissions.exists():
            previous = Task.objects.get(pk=self.pk)
            locked = ("school_class_id", "issued_at", "due_at", "late_penalty")
            if any(getattr(self, key) != getattr(previous, key) for key in locked):
                raise ValidationError("После получения ответов класс, даты и размер штрафа менять нельзя.")


class SubmissionQuerySet(models.QuerySet):
    def visible_to(self, user):
        if not user.is_authenticated:
            return self.none()
        if user.is_superuser:
            return self
        if user.is_staff:
            return self.filter(task__teacher=user)
        return self.filter(student=user)


class Submission(models.Model):
    task = models.ForeignKey(Task, on_delete=models.PROTECT, related_name="submissions", verbose_name="Задание")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="submissions", verbose_name="Ученик")
    answer = models.TextField("Текст ответа")
    submitted_at = models.DateTimeField("Дата сдачи", default=timezone.now, editable=False)
    mark = models.PositiveSmallIntegerField("Оценка до штрафа", null=True, blank=True, validators=[MinValueValidator(2), MaxValueValidator(5)])
    feedback = models.TextField("Комментарий учителя", blank=True)
    graded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="graded_submissions", verbose_name="Кто проверил")
    graded_at = models.DateTimeField("Дата проверки", null=True, blank=True)
    objects = SubmissionQuerySet.as_manager()

    class Meta:
        ordering = ["-submitted_at", "-pk"]
        verbose_name = "Ответ ученика"
        verbose_name_plural = "Ответы учеников"
        constraints = [
            models.UniqueConstraint(fields=["task", "student"], name="one_submission_per_student_task"),
            models.CheckConstraint(condition=Q(mark__isnull=True) | Q(mark__gte=2, mark__lte=5), name="submission_mark_range"),
            models.CheckConstraint(condition=(Q(mark__isnull=True, graded_by__isnull=True, graded_at__isnull=True) | Q(mark__isnull=False, graded_by__isnull=False, graded_at__isnull=False)), name="submission_grade_metadata"),
        ]

    def __str__(self):
        return f"{self.student}: {self.task.title}"

    def get_absolute_url(self):
        return reverse("tasks:submission", args=[self.pk])

    @property
    def is_late(self):
        return self.submitted_at > self.task.due_at

    @property
    def final_mark(self):
        if self.mark is None:
            return None
        return max(2, self.mark - (self.task.late_penalty if self.is_late else 0))

    def clean(self):
        super().clean()
        if self.student_id and self.task_id:
            if self.student.is_staff or self.student.school_class_id != self.task.school_class_id:
                raise ValidationError("Ответ может отправить только ученик класса, которому выдано задание.")
        if self.graded_by_id and not self.graded_by.is_staff:
            raise ValidationError({"graded_by": "Оценку выставляет учитель."})
