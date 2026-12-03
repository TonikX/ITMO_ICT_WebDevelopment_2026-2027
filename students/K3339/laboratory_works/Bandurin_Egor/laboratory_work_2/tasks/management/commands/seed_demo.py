import os
from datetime import timedelta

from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import get_random_string

from tasks.models import SchoolClass, Subject, Submission, Task, User


class Command(BaseCommand):
    help = "Создать классы, задания и ответы для демонстрации"

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.environ.get("DEMO_PASSWORD") or get_random_string(16)
        group, _ = SchoolClass.objects.get_or_create(name="K3339")
        other_group, _ = SchoolClass.objects.get_or_create(name="K3340")
        accounts = [
            ("teacher", "Алексей", "Смирнов", None, True),
            ("teacher2", "Ольга", "Крылова", None, True),
            ("student", "Иван", "Петров", group, False),
            ("anna", "Анна", "Соколова", group, False),
            ("dmitry", "Дмитрий", "Волков", group, False),
            ("maria", "Мария", "Орлова", group, False),
            ("oleg", "Олег", "Зайцев", other_group, False),
        ]
        users = {}
        created_users = False
        for username, first, last, school_class, staff in accounts:
            user, created = User.objects.get_or_create(username=username, defaults={"first_name": first, "last_name": last, "school_class": school_class, "is_staff": staff})
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
                created_users = True
            users[username] = user
        permissions = Permission.objects.filter(content_type__app_label="tasks", codename__in=[
            "view_schoolclass", "view_subject", "add_task", "change_task", "view_task", "view_submission", "change_submission",
        ])
        for username in ("teacher", "teacher2"):
            users[username].user_permissions.add(*permissions)
        subjects = [Subject.objects.get_or_create(name=name)[0] for name in ("Веб-программирование", "Базы данных", "Python")]
        descriptions = [
            ("Сокеты и обмен сообщениями", 0, "Реализуйте TCP-сервер и клиент. Клиент передаёт два числа, сервер возвращает их сумму.\nОпишите формат сообщений и обработку ошибок. В ответе приведите код и пример обмена."),
            ("Модели данных Django", 0, "Опишите модели владельца, автомобиля и периода владения.\nВыберите типы полей, настройте внешние ключи и выполните миграции. Объясните выбор связи между владельцем и автомобилем."),
            ("Связи многие ко многим", 0, "Создайте промежуточную модель для связи студентов и курсов.\nСохраните дату записи и статус прохождения. Приведите пример запроса к связанным данным."),
            ("Шаблоны и формы", 0, "Создайте форму добавления книги и список книг на Django.\nОбработайте GET и POST, ошибки валидации и перенаправление после сохранения. Покажите основные фрагменты решения."),
            ("SELECT и агрегатные функции", 1, "Для таблицы заказов составьте SQL-запросы: сумма продаж по месяцам, пять самых популярных товаров, клиенты без заказов.\nОбъясните различие WHERE и HAVING."),
            ("Внешние ключи и ограничения", 1, "Спроектируйте таблицы классов, учеников и оценок.\nВыберите первичные ключи и правила удаления. Приведите ограничения, исключающие повторную оценку за одно задание."),
            ("Функции и коллекции Python", 2, "Напишите функцию группировки записей по предмету.\nВерните словарь списков, сохранив порядок записей. Добавьте примеры для пустого списка и повторяющихся предметов."),
            ("Обработка исключений", 2, "Реализуйте чтение чисел из текстового файла.\nОбработайте отсутствие файла и некорректные строки. Объясните, какие ошибки следует пропустить, а какие передать вызывающему коду."),
            ("Фильтрация и пагинация", 0, "Добавьте к каталогу поиск по названию, фильтр по категории и пагинацию.\nСохраните выбранные фильтры при переходе между страницами. Опишите обработку неправильного номера страницы."),
            ("Нормализация схемы", 1, "Нормализуйте таблицу, содержащую ученика, класс, несколько предметов и оценки.\nПокажите исходные зависимости и итоговую схему. Объясните, какие аномалии устраняет разбиение."),
            ("Тестирование функций", 2, "Напишите тесты функции расчёта средней оценки.\nПроверьте пустой список, одну оценку, несколько оценок и недопустимые значения. Объясните выбранные граничные случаи."),
            ("Авторизация пользователей", 0, "Реализуйте регистрацию, вход и выход пользователя.\nОграничьте изменение чужих записей. Опишите, какие проверки должны выполняться на сервере."),
        ]
        now = timezone.now().replace(second=0, microsecond=0)
        tasks = []
        for index, (title, subject, text) in enumerate(descriptions):
            issued = now + timedelta(days=2) if index == 11 else now - timedelta(days=10)
            due = now + timedelta(days=(index - 2) * 2)
            task, _ = Task.objects.get_or_create(title=title, school_class=group, defaults={
                "subject": subjects[subject], "teacher": users["teacher"], "text": text,
                "issued_at": issued, "due_at": due, "late_penalty": 1 if index % 3 == 0 else 0,
                "penalty_note": "Ответы принимаются и после срока. При опоздании применяется указанный штраф.",
            })
            tasks.append(task)
        for index in range(2):
            Task.objects.get_or_create(title=f"Практикум по SQL, часть {index + 1}", school_class=other_group, defaults={
                "subject": subjects[1], "teacher": users["teacher2"], "issued_at": now - timedelta(days=3),
                "due_at": now + timedelta(days=4 + index), "text": "Составьте запросы к таблицам учеников и оценок. Используйте JOIN, GROUP BY и агрегатные функции.",
            })
        answers = [
            ("student", 0, True, None, "Сервер принимает строку из двух целых чисел, разделённых пробелом.\nПосле разбора запроса возвращает сумму и символ новой строки. Некорректный ввод обрабатывается через ValueError.\nПример: запрос 12 30, ответ 42."),
            ("student", 1, False, 5, "Созданы модели Owner, Car и Ownership. Ownership хранит два внешних ключа и даты. Связь многие ко многим реализована через through='Ownership'."),
            ("student", 3, False, None, "Форма книги наследует ModelForm. При успешном POST вызывается save(), затем redirect(). При ошибке та же форма передаётся в шаблон с сообщениями валидации."),
            ("anna", 0, False, 5, "Реализован TCP-сервер. Запрос завершается переводом строки, ответ содержит сумму. Для завершения соединения используется контекстный менеджер."),
            ("anna", 1, False, 4, "Связи описаны внешними ключами. История владения вынесена в отдельную таблицу с датами начала и окончания."),
            ("dmitry", 0, True, 4, "Клиент отправляет числа в кодировке UTF-8. Сервер разбирает сообщение, складывает числа и возвращает результат."),
            ("maria", 2, False, None, "Промежуточная таблица Enrollment связывает ученика с курсом и хранит дату записи. Для запросов используются select_related и фильтрация по статусу."),
        ]
        for username, index, late, mark, answer in answers:
            task = tasks[index]
            submitted = task.due_at + timedelta(hours=2) if late else task.issued_at + timedelta(days=1)
            Submission.objects.get_or_create(task=task, student=users[username], defaults={
                "answer": answer, "submitted_at": submitted, "mark": mark,
                "graded_by": users["teacher"] if mark is not None else None,
                "graded_at": now - timedelta(hours=1) if mark is not None else None,
                "feedback": "Основная логика верна. Обратите внимание на обработку граничных случаев." if mark is not None else "",
            })
        self.stdout.write(self.style.SUCCESS("Готово: 2 класса, 3 предмета, 14 заданий и 7 ответов."))
        if created_users:
            self.stdout.write(f"Учитель: teacher. Ученик: student. Пароль демо-аккаунтов: {password}")
