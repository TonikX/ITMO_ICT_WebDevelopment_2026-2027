from django.db import models
from django.db.models import F, Q


class Room(models.Model):
    number = models.CharField(max_length=20, unique=True)

    class Meta:
        db_table = "room"


class Subject(models.Model):
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        db_table = "subject"


class Person(models.Model):
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)

    class Meta:
        abstract = True


class Teacher(Person):
    home_room = models.ForeignKey(Room, null=True, blank=True, on_delete=models.SET_NULL,
                                  related_name="teachers")
    subjects = models.ManyToManyField(Subject, through="TeacherSubject", related_name="teachers")

    class Meta:
        db_table = "teacher"


class TeacherSubject(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name="assignments")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="assignments")

    class Meta:
        db_table = "teacher_subject"
        unique_together = [("teacher", "subject")]


class StudyGroup(models.Model):
    code = models.CharField(max_length=30, unique=True)
    course = models.SmallIntegerField()

    class Meta:
        db_table = "study_group"
        constraints = [models.CheckConstraint(check=Q(course__gte=1), name="positive_course")]


class Student(Person):
    group = models.ForeignKey(StudyGroup, on_delete=models.PROTECT, related_name="students")

    class Meta:
        db_table = "student"


class Semester(models.Model):
    starts_on = models.DateField(unique=True)
    ends_on = models.DateField()

    class Meta:
        db_table = "semester"
        constraints = [models.CheckConstraint(check=Q(ends_on__gte=F("starts_on")),
                                             name="semester_dates")]


class Lesson(models.Model):
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="lessons")
    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT, related_name="lessons")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="lessons")
    group = models.ForeignKey(StudyGroup, on_delete=models.PROTECT, related_name="lessons")
    semester = models.ForeignKey(Semester, on_delete=models.PROTECT, related_name="lessons")
    weekday = models.SmallIntegerField()
    lesson_no = models.SmallIntegerField()

    class Meta:
        db_table = "lesson"
        unique_together = [
            ("semester", "weekday", "lesson_no", resource)
            for resource in ("teacher", "group", "room")
        ]
        constraints = [
            models.CheckConstraint(check=Q(weekday__range=(1, 7)), name="valid_weekday"),
            models.CheckConstraint(check=Q(lesson_no__gte=1), name="positive_lesson"),
        ]


class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="grades")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="grades")
    semester = models.ForeignKey(Semester, on_delete=models.PROTECT, related_name="grades")
    mark = models.SmallIntegerField()

    class Meta:
        db_table = "grade"
        unique_together = [("student", "subject", "semester")]
        constraints = [models.CheckConstraint(check=Q(mark__range=(2, 5)), name="valid_mark")]
