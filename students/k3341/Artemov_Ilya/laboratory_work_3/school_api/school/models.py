from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import connection, models, transaction
from django.db.models import F, Q
from django.db.models.functions import Coalesce

from .fields import FixedCharField


def lock_school_data():
    """Serialize domain writes so concurrent requests cannot bypass validation."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", [3341003])


class ValidatedModel(models.Model):
    class Meta:
        abstract = True

    def changed_links(self, *fields):
        if self._state.adding:
            return False
        return type(self).objects.filter(pk=self.pk).exclude(
            **{name: getattr(self, name) for name in fields}
        ).exists()

    @transaction.atomic
    def save(self, *args, **kwargs):
        lock_school_data()
        self.full_clean()
        return super().save(*args, **kwargs)

    @transaction.atomic
    def delete(self, *args, **kwargs):
        lock_school_data()
        return super().delete(*args, **kwargs)


class Classroom(ValidatedModel):
    class Kind(models.TextChoices):
        BASIC = "basic", "Для базовых дисциплин"
        PROFILE = "profile", "Для профильных дисциплин"

    number = models.CharField("Номер", max_length=16, unique=True)
    kind = models.CharField("Тип", max_length=7, choices=Kind.choices)

    class Meta:
        db_table = "classroom"
        ordering = ["number", "id"]
        verbose_name = "кабинет"
        verbose_name_plural = "кабинеты"
        constraints = [models.CheckConstraint(
            condition=Q(kind__in=["basic", "profile"]), name="classroom_kind_valid",
        )]

    def __str__(self):
        return self.number


class Teacher(ValidatedModel):
    last_name = models.CharField("Фамилия", max_length=100)
    first_name = models.CharField("Имя", max_length=100)
    patronymic = models.CharField("Отчество", max_length=100, null=True, blank=True)
    qualification = models.CharField("Квалификация", max_length=100, null=True, blank=True)
    role = models.CharField("Должность", max_length=100, null=True, blank=True)
    assigned_classroom = models.ForeignKey(
        Classroom, verbose_name="Закреплённый кабинет", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="assigned_teachers",
    )
    subjects = models.ManyToManyField(
        "Subject", through="TeachingAssignment", through_fields=("teacher", "subject"),
        related_name="teachers", verbose_name="Предметы",
    )

    class Meta:
        db_table = "teacher"
        ordering = ["last_name", "first_name", "id"]
        verbose_name = "учитель"
        verbose_name_plural = "учителя"

    def __str__(self):
        return " ".join(filter(None, [self.last_name, self.first_name, self.patronymic]))

    def validate_deletion(self):
        uncovered = Lesson.objects.filter(
            Q(teaching_assignment__teacher=self, actual_teacher=None)
            | Q(actual_teacher=self, teaching_assignment__teacher=None)
            | Q(actual_teacher=self, teaching_assignment__teacher=self)
        )
        if uncovered.exists():
            raise ValidationError("После удаления учителя останутся уроки без преподавателя. "
                                  "Сначала назначьте другого учителя или замену.")
        for lesson in self.replacement_lessons.select_related("teaching_assignment"):
            lesson.actual_teacher = None
            try:
                lesson.clean()
            except ValidationError as error:
                raise ValidationError("Нельзя снять замену. " + " ".join(error.messages)) from error

    @transaction.atomic
    def delete(self, *args, **kwargs):
        lock_school_data()
        self.validate_deletion()
        return super().delete(*args, **kwargs)


class Subject(ValidatedModel):
    name = models.CharField("Название", max_length=120, unique=True)

    class Meta:
        db_table = "subject"
        ordering = ["name", "id"]
        verbose_name = "предмет"
        verbose_name_plural = "предметы"

    @classmethod
    def matching_ids(cls, name):
        # Python handles Cyrillic even with PostgreSQL's C locale.
        key = name.strip().casefold()
        return [pk for pk, title in cls.objects.values_list("pk", "name") if title.strip().casefold() == key]

    def clean(self):
        if self.name and any(pk != self.pk for pk in self.matching_ids(self.name)):
            raise ValidationError({"name": "Предмет с таким названием уже существует."})

    def __str__(self):
        return self.name


class SchoolClass(ValidatedModel):
    label = models.CharField("Обозначение", max_length=8)
    academic_year = models.IntegerField("Год начала учебного года", validators=[MinValueValidator(1)])
    class_teacher = models.ForeignKey(
        Teacher, verbose_name="Классный руководитель", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="supervised_classes",
    )

    class Meta:
        db_table = "school_class"
        ordering = ["academic_year", "label", "id"]
        verbose_name = "учебный класс"
        verbose_name_plural = "учебные классы"
        constraints = [models.UniqueConstraint(
            fields=["academic_year", "label"], name="school_class_year_label_unique",
        )]

    def clean(self):
        if self.pk and (
            self.enrollments.exclude(quarter__academic_year=self.academic_year).exists()
            or self.teaching_assignments.exclude(quarter__academic_year=self.academic_year).exists()
        ):
            raise ValidationError({"academic_year": "Год класса должен совпадать с годом связанных четвертей."})

    def __str__(self):
        return f"{self.label} ({self.academic_year}/{self.academic_year + 1})"


class Quarter(ValidatedModel):
    academic_year = models.IntegerField("Год начала учебного года", validators=[MinValueValidator(1)])
    number = models.IntegerField("Номер", validators=[MinValueValidator(1), MaxValueValidator(4)])
    starts_on = models.DateField("Начало")
    ends_on = models.DateField("Окончание")

    class Meta:
        db_table = "quarter"
        ordering = ["academic_year", "number", "id"]
        verbose_name = "четверть"
        verbose_name_plural = "четверти"
        constraints = [
            models.UniqueConstraint(fields=["academic_year", "number"], name="quarter_year_number_unique"),
            models.CheckConstraint(condition=Q(number__range=(1, 4)), name="quarter_number_valid"),
            models.CheckConstraint(condition=Q(starts_on__lte=F("ends_on")), name="quarter_dates_ordered"),
        ]

    def clean(self):
        if self.starts_on and self.ends_on:
            if self.starts_on > self.ends_on:
                raise ValidationError({"ends_on": "Окончание четверти не может быть раньше начала."})
            if self.academic_year and self.number:
                for day in (self.starts_on, self.ends_on):
                    year_start = day.year if day.month >= 9 else day.year - 1
                    if year_start != self.academic_year:
                        raise ValidationError("Даты четверти должны входить в учебный год с 1 сентября по 31 августа.")
                others = Quarter.objects.exclude(pk=self.pk).filter(academic_year=self.academic_year)
                if others.filter(Q(number__lt=self.number, starts_on__gt=self.ends_on) |
                                 Q(number__gt=self.number, ends_on__lt=self.starts_on)).exists():
                    raise ValidationError("Даты четвертей должны соответствовать порядку их номеров.")
            if Quarter.objects.exclude(pk=self.pk).filter(
                starts_on__lte=self.ends_on, ends_on__gte=self.starts_on,
            ).exists():
                raise ValidationError("Периоды четвертей не должны пересекаться.")
        if self.pk and (
            self.enrollments.exclude(school_class__academic_year=self.academic_year).exists()
            or self.teaching_assignments.exclude(school_class__academic_year=self.academic_year).exists()
        ):
            raise ValidationError({"academic_year": "Год четверти должен совпадать с годом связанных классов."})

    def __str__(self):
        return f"{self.academic_year}/{self.academic_year + 1}, четверть {self.number}"


class Student(ValidatedModel):
    class Sex(models.TextChoices):
        MALE = "m", "Мальчик"
        FEMALE = "f", "Девочка"

    last_name = models.CharField("Фамилия", max_length=100)
    first_name = models.CharField("Имя", max_length=100)
    sex = FixedCharField("Пол", max_length=1, choices=Sex.choices)

    class Meta:
        db_table = "student"
        ordering = ["last_name", "first_name", "id"]
        verbose_name = "ученик"
        verbose_name_plural = "ученики"
        constraints = [models.CheckConstraint(condition=Q(sex__in=["m", "f"]), name="student_sex_valid")]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class TeachingAssignment(ValidatedModel):
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="teaching_assignments")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="teaching_assignments")
    quarter = models.ForeignKey(Quarter, on_delete=models.PROTECT, related_name="teaching_assignments")
    teacher = models.ForeignKey(
        Teacher, on_delete=models.SET_NULL, related_name="teaching_assignments", null=True, blank=True,
    )

    class Meta:
        db_table = "teaching_assignment"
        ordering = ["school_class_id", "quarter_id", "subject_id", "id"]
        verbose_name = "назначение учителя"
        verbose_name_plural = "назначения учителей"
        constraints = [models.UniqueConstraint(
            fields=["school_class", "subject", "quarter"], name="assignment_class_subject_quarter_unique",
        )]

    def clean(self):
        if self.school_class_id and self.quarter_id:
            if self.school_class.academic_year != self.quarter.academic_year:
                raise ValidationError({"quarter": "Учебные годы класса и четверти должны совпадать."})
            if self.changed_links("school_class_id", "quarter_id", "subject_id") and (
                self.grades.exists() or self.lessons.exists()
            ):
                raise ValidationError("У назначения с уроками или оценками можно изменить только учителя.")
        if self.pk:
            for lesson in self.lessons.all():
                lesson.teaching_assignment = self
                lesson.clean()

    def __str__(self):
        return f"{self.school_class.label}, {self.subject.name}, четверть {self.quarter.number}"


class Enrollment(ValidatedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrollments")
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="enrollments")
    quarter = models.ForeignKey(Quarter, on_delete=models.PROTECT, related_name="enrollments")

    class Meta:
        db_table = "enrollment"
        ordering = ["student__last_name", "student__first_name", "id"]
        verbose_name = "зачисление"
        verbose_name_plural = "зачисления"
        constraints = [models.UniqueConstraint(
            fields=["student", "quarter"], name="enrollment_student_quarter_unique",
        )]

    def clean(self):
        if self.school_class_id and self.quarter_id:
            if self.school_class.academic_year != self.quarter.academic_year:
                raise ValidationError({"quarter": "Учебные годы класса и четверти должны совпадать."})
            if self.changed_links("school_class_id", "quarter_id", "student_id") and self.grades.exists():
                raise ValidationError("Нельзя менять зачисление, по которому уже выставлены оценки.")

    def __str__(self):
        return f"{self.student}, {self.school_class.label}, четверть {self.quarter.number}"


class Lesson(ValidatedModel):
    teaching_assignment = models.ForeignKey(TeachingAssignment, on_delete=models.PROTECT, related_name="lessons")
    classroom = models.ForeignKey(Classroom, on_delete=models.PROTECT, related_name="lessons")
    actual_teacher = models.ForeignKey(
        Teacher, on_delete=models.SET_NULL, related_name="replacement_lessons", null=True, blank=True,
    )
    weekday = models.IntegerField("День недели", validators=[MinValueValidator(1), MaxValueValidator(7)])
    lesson_number = models.IntegerField("Номер урока", validators=[MinValueValidator(1)])

    class Meta:
        db_table = "lesson"
        ordering = ["weekday", "lesson_number", "teaching_assignment__school_class_id", "id"]
        verbose_name = "урок"
        verbose_name_plural = "уроки"
        constraints = [
            models.CheckConstraint(condition=Q(weekday__range=(1, 7)), name="lesson_weekday_valid"),
            models.CheckConstraint(condition=Q(lesson_number__gte=1), name="lesson_number_valid"),
        ]

    @property
    def effective_teacher(self):
        return self.actual_teacher or self.teaching_assignment.teacher

    def clean(self):
        if not self.teaching_assignment_id:
            return
        assignment = self.teaching_assignment
        teacher_id = self.actual_teacher_id or assignment.teacher_id
        if not teacher_id:
            raise ValidationError("Для урока нужно назначить преподавателя или указать замену.")
        conflicts = Lesson.objects.exclude(pk=self.pk).filter(
            teaching_assignment__quarter_id=assignment.quarter_id,
            weekday=self.weekday, lesson_number=self.lesson_number,
        ).annotate(effective_teacher_id=Coalesce("actual_teacher_id", "teaching_assignment__teacher_id"))
        errors = []
        if conflicts.filter(teaching_assignment__school_class_id=assignment.school_class_id).exists():
            errors.append("У класса уже есть занятие в это время.")
        if conflicts.filter(classroom_id=self.classroom_id).exists():
            errors.append("Кабинет уже занят в это время.")
        if conflicts.filter(effective_teacher_id=teacher_id).exists():
            errors.append("Преподаватель уже ведёт другой урок в это время.")
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.teaching_assignment}, день {self.weekday}, урок {self.lesson_number}"


class QuarterGrade(ValidatedModel):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="grades")
    teaching_assignment = models.ForeignKey(TeachingAssignment, on_delete=models.PROTECT, related_name="grades")
    value = models.IntegerField("Оценка", validators=[MinValueValidator(2), MaxValueValidator(5)])

    class Meta:
        db_table = "quarter_grade"
        ordering = ["enrollment_id", "teaching_assignment_id", "id"]
        verbose_name = "четвертная оценка"
        verbose_name_plural = "четвертные оценки"
        constraints = [
            models.UniqueConstraint(fields=["enrollment", "teaching_assignment"], name="grade_enrollment_assignment_unique"),
            models.CheckConstraint(condition=Q(value__range=(2, 5)), name="grade_value_valid"),
        ]

    def clean(self):
        if self.changed_links("enrollment_id", "teaching_assignment_id"):
            raise ValidationError("У выставленной оценки можно изменить только балл.")
        if self.enrollment_id and self.teaching_assignment_id:
            if (
                self.enrollment.school_class_id != self.teaching_assignment.school_class_id
                or self.enrollment.quarter_id != self.teaching_assignment.quarter_id
            ):
                raise ValidationError("Ученик и предмет должны относиться к одному классу и одной четверти.")

    def __str__(self):
        return f"{self.enrollment.student}, {self.teaching_assignment.subject}: {self.value}"
