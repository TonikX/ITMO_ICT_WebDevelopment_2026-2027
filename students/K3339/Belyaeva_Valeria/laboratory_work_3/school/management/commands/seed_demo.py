from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from school.models import AcademicYear, Classroom, Lesson, Quarter, QuarterGrade, SchoolClass, Student, Subject, Teacher, TeachingAssignment


class Command(BaseCommand):
    help = "Создаёт демонстрационные данные школы."

    @transaction.atomic
    def handle(self, *args, **options):
        year, _ = AcademicYear.objects.get_or_create(
            name="2026/2027", defaults={"start_date": date(2026, 9, 1), "end_date": date(2027, 5, 31)},
        )
        quarter, _ = Quarter.objects.get_or_create(
            academic_year=year, number=2, defaults={"start_date": date(2026, 11, 9), "end_date": date(2026, 12, 29)},
        )
        basic, _ = Classroom.objects.get_or_create(number="101", defaults={"category": Classroom.Category.BASIC})
        profile, _ = Classroom.objects.get_or_create(number="205", defaults={"category": Classroom.Category.PROFILE})
        info, _ = Subject.objects.get_or_create(name="Информатика")
        maths, _ = Subject.objects.get_or_create(name="Математика")
        ivanova, _ = Teacher.objects.get_or_create(
            first_name="Анна", last_name="Иванова",
            defaults={"position": "Учитель", "qualification": "Высшая", "assigned_classroom": profile},
        )
        smirnov, _ = Teacher.objects.get_or_create(
            first_name="Павел", last_name="Смирнов", defaults={"position": "Учитель", "qualification": "Первая"},
        )
        school_class, _ = SchoolClass.objects.get_or_create(
            academic_year=year, name="7А", defaults={"homeroom_teacher": ivanova},
        )
        assignments = []
        for teacher, subject in [(ivanova, info), (smirnov, maths), (ivanova, maths)]:
            assignment, _ = TeachingAssignment.objects.get_or_create(
                teacher=teacher, school_class=school_class, subject=subject, start_date=quarter.start_date,
                defaults={"end_date": quarter.end_date},
            )
            assignments.append(assignment)
        Lesson.objects.get_or_create(
            teaching_assignment=assignments[0], date=date(2026, 11, 23), lesson_number=2,
            defaults={"actual_teacher": smirnov, "classroom": profile, "status": Lesson.Status.COMPLETED},
        )
        Lesson.objects.get_or_create(
            teaching_assignment=assignments[1], date=date(2026, 11, 23), lesson_number=3,
            defaults={"actual_teacher": smirnov, "classroom": basic},
        )
        for first, last, sex, marks in [
            ("Маша", "Котова", Student.Sex.FEMALE, (5, 4)),
            ("Петя", "Орлов", Student.Sex.MALE, (3, 5)),
            ("Лена", "Соколова", Student.Sex.FEMALE, (4, None)),
        ]:
            student, _ = Student.objects.get_or_create(
                school_class=school_class, first_name=first, last_name=last, defaults={"sex": sex},
            )
            for subject, mark in zip((info, maths), marks):
                if mark is not None:
                    QuarterGrade.objects.get_or_create(student=student, subject=subject, quarter=quarter, defaults={"value": mark})

        self.stdout.write(f"Демо готово: класс {school_class.name} (id={school_class.pk}), четверть id={quarter.pk}.")
