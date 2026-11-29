from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from school.models import (
    Classroom, Enrollment, Lesson, Quarter, QuarterGrade, SchoolClass,
    Student, Subject, Teacher, TeachingAssignment, lock_school_data,
)


class Command(BaseCommand):
    help = "Загрузить учебные данные школы за вторую четверть 2026/2027 года."

    @transaction.atomic
    def handle(self, *args, **options):
        lock_school_data()
        quarter, _ = Quarter.objects.update_or_create(academic_year=2026, number=2, defaults={
            "starts_on": date(2026, 11, 2), "ends_on": date(2026, 12, 27),
        })
        rooms = {}
        for number, kind in [("101", "basic"), ("102", "basic"), ("201", "profile"), ("202", "profile")]:
            rooms[number], _ = Classroom.objects.update_or_create(number=number, defaults={"kind": kind})
        teachers = {}
        for last, first, patronymic, role, room in [
            ("Иванова", "Анна", "Сергеевна", "завуч", "101"),
            ("Петрова", "Елена", "Игоревна", "учитель", "102"),
            ("Сидоров", "Павел", "Андреевич", "учитель", "201"),
            ("Смирнов", "Алексей", "Олегович", "учитель", None),
        ]:
            teachers[last], _ = Teacher.objects.update_or_create(
                last_name=last, first_name=first, patronymic=patronymic,
                defaults={"role": role, "qualification": "высшая категория",
                          "assigned_classroom": rooms.get(room)},
            )
        groups = {}
        for label, teacher in [("7А", "Иванова"), ("7Б", "Петрова"), ("8А", None)]:
            groups[label], _ = SchoolClass.objects.update_or_create(
                label=label, academic_year=2026, defaults={"class_teacher": teachers.get(teacher)},
            )
        subjects = {name: Subject.objects.get_or_create(name=name)[0]
                    for name in ["Математика", "Информатика", "Русский язык"]}
        assignments = {}
        for group in ["7А", "7Б"]:
            for subject in subjects:
                teacher = "Петрова" if subject == "Русский язык" else {"7А": "Иванова", "7Б": "Сидоров"}[group]
                assignments[group, subject], _ = TeachingAssignment.objects.update_or_create(
                    school_class=groups[group], subject=subjects[subject], quarter=quarter,
                    defaults={"teacher": teachers[teacher]},
                )
        assignments["8А", "Математика"], _ = TeachingAssignment.objects.update_or_create(
            school_class=groups["8А"], subject=subjects["Математика"], quarter=quarter,
            defaults={"teacher": teachers["Иванова"]},
        )
        for group, subject, number, room, substitute in [
            ("7А", "Математика", 1, "101", None),
            ("7А", "Информатика", 2, "201", "Смирнов"),
            ("7А", "Русский язык", 3, "102", None),
            ("7Б", "Русский язык", 1, "102", None),
            ("7Б", "Математика", 2, "101", None),
            ("7Б", "Информатика", 3, "201", None),
            ("8А", "Математика", 4, "101", None),
        ]:
            Lesson.objects.update_or_create(
                teaching_assignment=assignments[group, subject], weekday=1, lesson_number=number,
                defaults={"classroom": rooms[room], "actual_teacher": teachers.get(substitute)},
            )
        for group, last, first, sex, values in [
            ("7А", "Орлов", "Иван", "m", [5, 5, 4]),
            ("7А", "Волкова", "Мария", "f", [4, 5, 4]),
            ("7А", "Соколов", "Денис", "m", [3, 4, 3]),
            ("7Б", "Лебедев", "Максим", "m", [3, 4, None]),
            ("7Б", "Белова", "Анна", "f", [4, 4, 4]),
            ("7Б", "Кузнецова", "Ольга", "f", [5, 5, None]),
        ]:
            student, _ = Student.objects.update_or_create(last_name=last, first_name=first, defaults={"sex": sex})
            enrollment, _ = Enrollment.objects.update_or_create(
                student=student, quarter=quarter, defaults={"school_class": groups[group]},
            )
            for subject, value in zip(subjects, values):
                if value is not None:
                    QuarterGrade.objects.update_or_create(
                        enrollment=enrollment, teaching_assignment=assignments[group, subject], defaults={"value": value},
                    )
        self.stdout.write(self.style.SUCCESS(
            f"Учебные данные загружены. Четверть id={quarter.pk}, класс 7А id={groups['7А'].pk}."
        ))
