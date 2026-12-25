from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.timezone import localdate

from core.models import (Room, Subject, StudyGroup, Semester, Student, Teacher,
                         TeacherSubject, Lesson, Grade)


class Command(BaseCommand):
    help = "Заполнить пустую учебную базу без создания учётных записей"

    @transaction.atomic
    def handle(self, **options):
        if any(model.objects.exists() for model in (Room, Subject, StudyGroup, Semester, Teacher)):
            raise CommandError("Для демонстрации нужна пустая предметная база.")
        today = localdate()
        month = 1 if today.month <= 6 else 7
        term = Semester.objects.create(
            starts_on=date(today.year, month, 1),
            ends_on=date(today.year, 6, 30) if month == 1 else date(today.year, 12, 31))
        first, second, empty = [StudyGroup.objects.create(code=code, course=course)
                                for code, course in [("ИС-11", 1), ("ИС-12", 1), ("ИС-21", 2)]]
        a, b, c = [Student.objects.create(first_name=name, last_name=last, group=group)
                   for name, last, group in [("Ирина", "Белова", first), ("Антон", "Орлов", first),
                                             ("Инна", "Петрова", second)]]
        room, lab = [Room.objects.create(number=x) for x in ("201", "305А")]
        math, programming = [Subject.objects.create(name=x) for x in ("Математика", "Информатика")]
        t = Teacher.objects.create(first_name="Анна", last_name="Волкова", home_room=room)
        u = Teacher.objects.create(first_name="Павел", last_name="Серов")
        for teacher, subject in [(t, math), (t, programming), (u, programming)]:
            TeacherSubject.objects.create(teacher=teacher, subject=subject)
        for group, number, teacher, subject, place in [
            (first, 1, t, math, room), (first, 2, u, programming, lab),
            (first, 3, t, math, room), (second, 2, t, math, room)
        ]:
            Lesson.objects.create(group=group, semester=term, weekday=1, lesson_no=number,
                                  teacher=teacher, subject=subject, room=place)
        for student, subject, mark in [(a, math, 5), (a, programming, 4), (b, math, 3), (c, math, 5)]:
            Grade.objects.create(student=student, semester=term, subject=subject, mark=mark)
        self.stdout.write(f"semester={term.pk} group={first.pk} teacher={t.pk} subject={math.pk}")
