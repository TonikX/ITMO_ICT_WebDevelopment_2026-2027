from datetime import timedelta
from secrets import token_urlsafe

from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from homework.models import Assignment, SchoolClass, Subject, Submission, User


LESSONS = [
    ("Математика", "Квадратные уравнения", "Решите уравнения x² − 5x + 6 = 0 и x² + 2x − 8 = 0. Для каждого уравнения объясните способ решения.", 2),
    ("Информатика", "Алгоритмы сортировки", "Сравните сортировку вставками и сортировку выбором. Приведите пример работы обеих сортировок на одном массиве.", 3),
    ("Физика", "Закон Ома", "Определите силу тока в цепи при напряжении 12 В и сопротивлении 4 Ом. Запишите формулу и единицы измерения.", 4),
    ("Русский язык", "Сложноподчинённые предложения", "Составьте три предложения с разными видами придаточных. Обозначьте грамматические основы.", 5),
    ("История", "Реформы Петра I", "Выберите две реформы и объясните их влияние на государственное управление.", 6),
    ("Информатика", "Двоичная система счисления", "Переведите 19, 42 и 75 в двоичную систему. Выполните проверку обратным переводом.", 7),
    ("Математика", "График линейной функции", "Постройте график y = 2x − 3 и найдите его точки пересечения с осями координат.", 8),
    ("Физика", "Последовательное соединение", "Найдите общее сопротивление двух резисторов с сопротивлениями 3 Ом и 5 Ом.", 9),
    ("Информатика", "Проверка условий", "Составьте таблицу истинности для выражения (A и B) или не C.", -1),
    ("Математика", "Системы линейных уравнений", "Решите систему уравнений методом подстановки и проверьте ответ.", 10),
    ("Информатика", "Задачи на циклы", "Опишите алгоритм нахождения суммы чисел от 1 до N. Оцените число операций.", 11),
    ("Информатика", "Двоичный поиск", "Объясните, почему двоичный поиск требует упорядоченных данных. Приведите пример.", 12),
    ("Информатика", "Множества и словари", "Приведите по одному примеру задачи для множества и словаря. Обоснуйте выбор структуры.", 13),
    ("Информатика", "Строковые операции", "Опишите алгоритм проверки строки на палиндром. Добавьте пример входных данных.", 14),
]


class Command(BaseCommand):
    help = "Добавить учебные классы, задания, учеников и демонстрационные ответы."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Пароль только для новых демонстрационных аккаунтов.")

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()
        primary_class, _ = SchoolClass.objects.get_or_create(name="9А")
        second_class, _ = SchoolClass.objects.get_or_create(name="9Б")
        created_accounts = []

        def demo_user(username, *, first_name, last_name, school_class=None, is_staff=False):
            user, created = User.objects.get_or_create(username=username, defaults={
                "first_name": first_name, "last_name": last_name,
                "school_class": school_class, "is_staff": is_staff,
            })
            if created:
                password = options["password"] or token_urlsafe(15)
                user.set_password(password)
                user.save(update_fields=["password"])
                created_accounts.append((username, password))
            return user, created

        teacher, created = demo_user(
            "demo_teacher", first_name="Мария", last_name="Орлова", is_staff=True,
        )
        if not teacher.is_staff:
            self.stderr.write("Логин demo_teacher занят обычным пользователем.")
            return
        if created:
            teacher.user_permissions.add(*Permission.objects.filter(
                content_type__app_label="homework", content_type__model="submission",
                codename__in=["view_submission", "change_submission"],
            ))
        students = []
        for number, (first_name, last_name) in enumerate((
            ("Анна", "Волкова"), ("Иван", "Морозов"), ("Олег", "Соколов"),
            ("Дарья", "Козлова"), ("Андрей", "Романов"), ("Елена", "Мельникова"),
            ("Павел", "Белов"), ("Ирина", "Гусева"), ("София", "Николаева"),
            ("Кирилл", "Фёдоров"), ("Полина", "Васильева"),
        ), start=1):
            username = "demo_student" if number == 1 else f"demo_student{number}"
            student, _ = demo_user(
                username, first_name=first_name, last_name=last_name, school_class=primary_class,
            )
            students.append(student)
        demo_user("demo_other_class", first_name="Алина", last_name="Ильина", school_class=second_class)

        assignments = {}
        for subject_name, title, description, days in LESSONS:
            subject, _ = Subject.objects.get_or_create(name=subject_name)
            assignment, _ = Assignment.objects.get_or_create(
                title=title, teacher=teacher, school_class=primary_class,
                defaults={
                    "subject": subject, "issued_on": today - timedelta(days=3),
                    "due_on": today + timedelta(days=days), "description": description,
                    "penalties": "За сдачу после срока преподаватель может снизить оценку на один балл.",
                },
            )
            assignments[title] = assignment
        Assignment.objects.get_or_create(
            title="Упрощение выражений", school_class=second_class, teacher=teacher,
            defaults={
                "subject": Subject.objects.get(name="Математика"), "issued_on": today,
                "due_on": today + timedelta(days=4),
                "description": "Упростите выражение 2a + 3a − a и приведите подобные слагаемые.",
            },
        )

        for number, (title, answer, grade) in enumerate((
            ("Квадратные уравнения", "Для первого уравнения корни 2 и 3. Для второго корни 2 и −4.", 5),
            ("Алгоритмы сортировки", "Вставки перемещают элемент в подходящую позицию. Выбор ищет минимум в оставшейся части массива.", None),
            ("Закон Ома", "По закону Ома I = U / R. Получаем I = 12 / 4 = 3 А.", 4),
            ("Проверка условий", "Выражение истинно, если A и B истинны или C ложно.", None),
        ), start=1):
            student = students[number - 1]
            if student.school_class_id == primary_class.pk and not student.is_staff:
                Submission.objects.get_or_create(
                    assignment=assignments[title], student=student, defaults={"answer": answer, "grade": grade},
                )

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))
        for username, password in created_accounts:
            self.stdout.write(f"{username} / {password}")
