from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q


class AcademicYear(models.Model):
    name = models.CharField(max_length=9, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        permissions = [("manage_school", "Может управлять школьными данными")]
        constraints = [
            models.CheckConstraint(condition=Q(start_date__lte=F("end_date")), name="year_dates_order"),
        ]

    def __str__(self):
        return self.name


class Quarter(models.Model):
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="quarters")
    number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(4)])
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["academic_year", "number"], name="unique_quarter_number"),
            models.CheckConstraint(condition=Q(start_date__lte=F("end_date")), name="quarter_dates_order"),
            models.CheckConstraint(condition=Q(number__range=(1, 4)), name="quarter_number_range"),
        ]

    def __str__(self):
        return f"{self.academic_year}, четверть {self.number}"


class Classroom(models.Model):
    class Category(models.TextChoices):
        BASIC = "basic", "Базовый"
        PROFILE = "profile", "Профильный"

    number = models.CharField(max_length=10, unique=True)
    category = models.CharField(max_length=7, choices=Category.choices)

    def __str__(self):
        return self.number


class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="teacher",
    )
    last_name = models.CharField(max_length=150)
    first_name = models.CharField(max_length=150)
    patronymic = models.CharField(max_length=150, blank=True)
    qualification = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    assigned_classroom = models.ForeignKey(
        Classroom, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_teachers",
    )
    dismissed_on = models.DateField(null=True, blank=True, editable=False)

    def __str__(self):
        return f"{self.last_name} {self.first_name} {self.patronymic}".strip()


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class SchoolClass(models.Model):
    name = models.CharField(max_length=10)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="classes")
    homeroom_teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, related_name="homerooms")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["academic_year", "name"], name="unique_class_name"),
        ]

    def __str__(self):
        return f"{self.name} ({self.academic_year})"


class Student(models.Model):
    class Sex(models.TextChoices):
        MALE = "male", "Мальчик"
        FEMALE = "female", "Девочка"

    last_name = models.CharField(max_length=150)
    first_name = models.CharField(max_length=150)
    sex = models.CharField(max_length=6, choices=Sex.choices)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="students")
    withdrawn_on = models.DateField(null=True, blank=True, editable=False)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class TeachingAssignment(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, related_name="assignments")
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="assignments")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="assignments")
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(start_date__lte=F("end_date")), name="assignment_dates_order"),
        ]


class Lesson(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Запланирован"
        COMPLETED = "completed", "Проведён"
        CANCELLED = "cancelled", "Отменён"

    teaching_assignment = models.ForeignKey(TeachingAssignment, on_delete=models.PROTECT, related_name="lessons")
    date = models.DateField()
    lesson_number = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=9, choices=Status.choices, default=Status.PLANNED)
    actual_teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, related_name="taught_lessons")
    classroom = models.ForeignKey(Classroom, on_delete=models.PROTECT, related_name="lessons")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["date", "lesson_number", "classroom"], condition=~Q(status="cancelled"),
                name="unique_classroom_slot",
            ),
            models.UniqueConstraint(
                fields=["date", "lesson_number", "actual_teacher"], condition=~Q(status="cancelled"),
                name="unique_teacher_slot",
            ),
        ]


class QuarterGrade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="grades")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="grades")
    quarter = models.ForeignKey(Quarter, on_delete=models.PROTECT, related_name="grades")
    value = models.PositiveSmallIntegerField(validators=[MinValueValidator(2), MaxValueValidator(5)])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["student", "subject", "quarter"], name="unique_quarter_grade"),
            models.CheckConstraint(condition=Q(value__range=(2, 5)), name="quarter_grade_range"),
        ]
