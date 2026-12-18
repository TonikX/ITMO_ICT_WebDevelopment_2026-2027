from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    school_class = models.CharField("Класс", max_length=10, blank=True)

    def __str__(self):
        full_name = self.get_full_name()
        if full_name == "":
            return self.username
        return full_name


class Subject(models.Model):
    name = models.CharField("Название", max_length=100)

    class Meta:
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"

    def __str__(self):
        return self.name


class Homework(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="Предмет")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Преподаватель")
    title = models.CharField("Тема", max_length=200)
    text = models.TextField("Текст задания")
    # функция без скобок: сегодняшняя дата берётся в момент создания задания
    issue_date = models.DateField("Дата выдачи", default=timezone.localdate)
    deadline = models.DateField("Срок сдачи")
    penalty = models.CharField("Штрафы", max_length=200, blank=True)

    class Meta:
        verbose_name = "Домашнее задание"
        verbose_name_plural = "Домашние задания"
        # минус = сортировка по убыванию, сначала новые
        ordering = ["-issue_date", "-id"]

    def __str__(self):
        return f"{self.subject}: {self.title}"


class Submission(models.Model):
    GRADES = [(2, "2"), (3, "3"), (4, "4"), (5, "5")]

    homework = models.ForeignKey(
        Homework, on_delete=models.CASCADE, related_name="submissions", verbose_name="Задание"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions", verbose_name="Ученик"
    )
    text = models.TextField("Ответ")
    # ставится только при создании, поэтому оценка в админке дату не меняет
    submitted_at = models.DateTimeField("Дата сдачи", auto_now_add=True)
    grade = models.PositiveSmallIntegerField("Оценка", choices=GRADES, null=True, blank=True)

    class Meta:
        verbose_name = "Сданная работа"
        verbose_name_plural = "Сданные работы"
        # один ученик сдаёт одно задание только один раз
        unique_together = ["homework", "student"]

    def __str__(self):
        return f"{self.student} — {self.homework}"
