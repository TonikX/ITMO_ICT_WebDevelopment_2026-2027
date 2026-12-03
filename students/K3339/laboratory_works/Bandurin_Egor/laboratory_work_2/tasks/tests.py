from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import SignUpForm, TaskForm
from .models import SchoolClass, Subject, Submission, Task, User


class BoardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.group = SchoolClass.objects.create(name="K3339")
        cls.other_group = SchoolClass.objects.create(name="K3340")
        cls.subject = Subject.objects.create(name="Веб-программирование")
        cls.teacher = User.objects.create_user("teacher", password="Teacher-Strong-26", is_staff=True, first_name="Алексей", last_name="Смирнов")
        cls.other_teacher = User.objects.create_user("other_teacher", is_staff=True)
        cls.student = User.objects.create_user("student", password="Student-Strong-26", first_name="Иван", last_name="Петров", school_class=cls.group)
        cls.classmate = User.objects.create_user("anna", first_name="Анна", last_name="Соколова", school_class=cls.group)
        cls.outsider = User.objects.create_user("outsider", first_name="Олег", last_name="Зайцев", school_class=cls.other_group)
        cls.now = timezone.now().replace(second=0, microsecond=0)
        cls.task = Task.objects.create(title="Модели данных Django", subject=cls.subject, school_class=cls.group, teacher=cls.teacher, issued_at=cls.now - timedelta(days=4), due_at=cls.now + timedelta(days=2), text="Опишите модель и связи.")
        cls.foreign_task = Task.objects.create(title="Чужой класс", subject=cls.subject, school_class=cls.other_group, teacher=cls.other_teacher, issued_at=cls.now - timedelta(days=4), due_at=cls.now + timedelta(days=2), text="Задание другого класса.")
        cls.teacher.user_permissions.add(*Permission.objects.filter(content_type__app_label="tasks", codename__in=["view_task", "change_task", "add_task", "view_submission", "change_submission"]))

    def student_login(self):
        self.client.force_login(self.student)

    def teacher_login(self):
        self.client.force_login(self.teacher)

    def make_submission(self, **changes):
        values = {"task": self.task, "student": self.student, "answer": "Моё решение", "submitted_at": self.now}
        values.update(changes)
        return Submission.objects.create(**values)

    def test_board_requires_login(self):
        for name in ("tasks:list", "tasks:mine", "tasks:gradebook", "tasks:review"):
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 302)

    def test_signup_creates_student_with_class_and_hashed_password(self):
        response = self.client.post(reverse("tasks:signup"), {
            "username": "new_student", "first_name": "Мария", "last_name": "Орлова", "school_class": self.group.pk,
            "password1": "Signup-Strong-26", "password2": "Signup-Strong-26", "is_staff": "1", "is_superuser": "1",
        })
        user = User.objects.get(username="new_student")
        self.assertRedirects(response, reverse("tasks:list"))
        self.assertEqual(user.school_class, self.group)
        self.assertTrue(user.check_password("Signup-Strong-26"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))

    def test_signup_requires_name_class_and_valid_password(self):
        form = SignUpForm({"username": "invalid", "password1": "123", "password2": "different"})
        self.assertFalse(form.is_valid())
        for key in ("first_name", "last_name", "school_class", "password2"):
            self.assertIn(key, form.errors)

    def test_login_and_post_logout(self):
        response = self.client.post(reverse("login"), {"username": "student", "password": "Student-Strong-26"})
        self.assertRedirects(response, reverse("tasks:list"))
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_student_sees_only_own_class_and_published_tasks(self):
        Task.objects.create(title="План на следующую неделю", subject=self.subject, teacher=self.teacher, school_class=self.group, issued_at=self.now + timedelta(days=1), due_at=self.now + timedelta(days=4), text="Пока не выдано")
        self.student_login()
        response = self.client.get(reverse("tasks:list"), {"group": self.other_group.pk})
        self.assertContains(response, self.task.title)
        self.assertNotContains(response, self.foreign_task.title)
        self.assertNotContains(response, "План на следующую неделю")

    def test_foreign_class_and_future_tasks_cannot_be_opened_or_submitted(self):
        future = Task.objects.create(title="Ещё не выдано", subject=self.subject, teacher=self.teacher, school_class=self.group, issued_at=self.now + timedelta(days=1), due_at=self.now + timedelta(days=4), text="План")
        self.student_login()
        for task in (self.foreign_task, future):
            for method in (self.client.get, self.client.post):
                self.assertEqual(method(task.get_absolute_url(), {"answer": "Подмена"}).status_code, 404)
        self.assertEqual(Submission.objects.count(), 0)
    def test_search_is_case_insensitive_and_filters_by_subject_and_deadline(self):
        self.student_login()
        response = self.client.get(reverse("tasks:list"), {"q": "МОДЕЛИ", "subject": self.subject.pk, "status": "open"})
        self.assertContains(response, self.task.title)
        response = self.client.get(reverse("tasks:list"), {"q": "Несуществующее"})
        self.assertContains(response, "Заданий не найдено")
        self.assertNotContains(self.client.get(reverse("tasks:list"), {"status": "closed"}), self.task.title)

    def test_pagination_preserves_search_filters(self):
        self.student_login()
        for index in range(8):
            Task.objects.create(title=f"Поиск задание {index}", subject=self.subject, school_class=self.group, teacher=self.teacher, issued_at=self.now, due_at=self.now + timedelta(days=3), text="Текст")
        response = self.client.get(reverse("tasks:list"), {"q": "Поиск", "subject": self.subject.pk})
        self.assertContains(response, "Страница 1 из 2")
        self.assertContains(response, "page=2")
        self.assertContains(response, f"subject={self.subject.pk}")
        second = self.client.get(reverse("tasks:list"), {"q": "Поиск", "page": 2})
        self.assertContains(second, "Поиск задание 7")
        self.assertEqual(self.client.get(reverse("tasks:list"), {"page": "oops"}).status_code, 200)

    def test_student_submits_text_without_controlling_grade_or_identity(self):
        self.student_login()
        self.assertRedirects(self.client.post(self.task.get_absolute_url(), {"answer": "Решение ученика", "student": self.classmate.pk, "mark": 5}), self.task.get_absolute_url())
        submission = Submission.objects.get()
        self.assertEqual(submission.student, self.student)
        self.assertEqual(submission.answer, "Решение ученика")
        self.assertIsNone(submission.mark)
        self.assertIsNone(submission.graded_by)

    def test_empty_answer_is_not_saved(self):
        self.student_login()
        response = self.client.post(self.task.get_absolute_url(), {"answer": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Submission.objects.count(), 0)

    def test_repeat_submission_does_not_replace_original(self):
        self.make_submission()
        self.student_login()
        self.client.post(self.task.get_absolute_url(), {"answer": "Заменить ответ"})
        self.assertEqual(Submission.objects.get().answer, "Моё решение")
        self.assertEqual(Submission.objects.count(), 1)

    def test_student_cannot_read_another_students_answer(self):
        other = self.make_submission(student=self.classmate, answer="Чужой закрытый ответ")
        self.student_login()
        self.assertNotContains(self.client.get(reverse("tasks:mine")), "Чужой закрытый ответ")
        self.assertEqual(self.client.get(other.get_absolute_url()).status_code, 404)

    def test_student_cannot_create_tasks_or_grade_answers(self):
        submission = self.make_submission()
        self.student_login()
        for url in (reverse("tasks:create"), reverse("tasks:edit", args=[self.task.pk]), reverse("tasks:grade", args=[submission.pk]), reverse("tasks:review")):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, {"mark": 5}).status_code, 403)
        submission.refresh_from_db()
        self.assertIsNone(submission.mark)

    def test_teacher_cannot_send_student_answers(self):
        self.teacher_login()
        self.assertEqual(self.client.post(self.task.get_absolute_url(), {"answer": "Текст"}).status_code, 403)

    def test_teacher_creates_task_from_site(self):
        self.teacher_login()
        response = self.client.post(reverse("tasks:create"), {
            "title": "Новое задание", "subject": self.subject.pk, "school_class": self.group.pk,
            "issued_at": self.now.isoformat(), "due_at": (self.now + timedelta(days=4)).isoformat(),
            "text": "Описание задания", "late_penalty": 1, "penalty_note": "Один балл", "teacher": self.other_teacher.pk,
        })
        task = Task.objects.get(title="Новое задание")
        self.assertEqual(task.teacher, self.teacher)
        self.assertRedirects(response, task.get_absolute_url())

    def test_wrong_deadline_is_rejected_in_form(self):
        form = TaskForm({"title": "Неверные даты", "subject": self.subject.pk, "school_class": self.group.pk, "issued_at": self.now.isoformat(), "due_at": (self.now - timedelta(days=1)).isoformat(), "text": "Текст", "late_penalty": 0}, instance=Task(teacher=self.teacher))
        self.assertFalse(form.is_valid())

    def test_foreign_teacher_cannot_edit_or_grade(self):
        submission = self.make_submission()
        self.client.force_login(self.other_teacher)
        self.assertEqual(self.client.get(reverse("tasks:edit", args=[self.task.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("tasks:grade", args=[submission.pk]), {"mark": 5}).status_code, 404)

    def test_teacher_review_lists_only_own_ungraded_answers(self):
        self.make_submission(answer="Нужно проверить")
        Submission.objects.create(task=self.foreign_task, student=self.outsider, answer="Другому учителю")
        self.teacher_login()
        response = self.client.get(reverse("tasks:review"))
        self.assertContains(response, self.student.last_name)
        self.assertNotContains(response, self.outsider.last_name)

    def test_teacher_grades_from_site_and_grade_appears_in_journal(self):
        submission = self.make_submission()
        self.teacher_login()
        response = self.client.post(reverse("tasks:grade", args=[submission.pk]), {"mark": 5, "feedback": "Верное решение"})
        self.assertRedirects(response, submission.get_absolute_url())
        submission.refresh_from_db()
        self.assertEqual(submission.final_mark, 5)
        self.assertEqual(submission.graded_by, self.teacher)
        self.assertIsNotNone(submission.graded_at)
        self.assertContains(self.client.get(submission.get_absolute_url()), "Верное решение")
        self.student_login()
        self.assertContains(self.client.get(reverse("tasks:gradebook")), 'class="mark"')

    def test_invalid_mark_does_not_change_submission(self):
        submission = self.make_submission()
        self.teacher_login()
        response = self.client.post(reverse("tasks:grade", args=[submission.pk]), {"mark": 6, "feedback": ""})
        self.assertEqual(response.status_code, 200)
        submission.refresh_from_db()
        self.assertIsNone(submission.mark)

    def test_late_penalty_and_minimum_grade(self):
        self.task.late_penalty = 3
        self.task.save()
        submission = self.make_submission(submitted_at=self.task.due_at + timedelta(minutes=1), mark=4, graded_by=self.teacher, graded_at=self.now)
        self.assertTrue(submission.is_late)
        self.assertEqual(submission.final_mark, 2)
        submission.submitted_at = self.task.due_at
        self.assertFalse(submission.is_late)
        self.assertEqual(submission.final_mark, 4)

    def test_database_rejects_duplicate_answer_and_out_of_range_grade(self):
        self.make_submission()
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_submission()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Submission.objects.filter(task=self.task).update(mark=9, graded_by=self.teacher, graded_at=self.now)

    def test_database_rejects_grade_without_grader_and_date(self):
        submission = self.make_submission()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Submission.objects.filter(pk=submission.pk).update(mark=5)

    def test_task_dates_and_penalty_are_locked_after_first_answer(self):
        self.make_submission()
        form = TaskForm(instance=self.task)
        for name in ("school_class", "issued_at", "due_at", "late_penalty"):
            self.assertTrue(form.fields[name].disabled)
        self.task.due_at += timedelta(days=1)
        with self.assertRaises(ValidationError):
            self.task.full_clean()

    def test_journal_contains_all_classmates_but_not_other_classes(self):
        self.make_submission()
        self.student_login()
        response = self.client.get(reverse("tasks:gradebook"), {"group": self.other_group.pk})
        self.assertContains(response, self.student.last_name)
        self.assertContains(response, self.classmate.last_name)
        self.assertNotContains(response, self.outsider.last_name)
        self.assertContains(response, "Не сдано")
        self.assertContains(response, "На проверке")

    def test_teacher_can_select_class_in_journal(self):
        self.teacher_login()
        response = self.client.get(reverse("tasks:gradebook"), {"group": self.other_group.pk})
        self.assertContains(response, self.outsider.last_name)
        self.assertNotContains(response, self.classmate.last_name)

    def test_admin_grading_uses_current_teacher_and_timestamp(self):
        submission = self.make_submission()
        self.teacher_login()
        url = reverse("admin:tasks_submission_change", args=[submission.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, {"mark": 4, "feedback": "Проверено в админке", "_save": "Сохранить"})
        self.assertEqual(response.status_code, 302)
        submission.refresh_from_db()
        self.assertEqual(submission.mark, 4)
        self.assertEqual(submission.graded_by, self.teacher)
        self.assertIsNotNone(submission.graded_at)

    def test_answer_html_is_escaped(self):
        submission = self.make_submission(answer='<script>alert("x")</script>')
        self.student_login()
        response = self.client.get(submission.get_absolute_url())
        self.assertContains(response, "&lt;script&gt;")
        self.assertNotContains(response, "<script>")

    def test_forms_are_csrf_protected(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("tasks:signup"), {}).status_code, 403)
        client.force_login(self.student)
        self.assertEqual(client.post(self.task.get_absolute_url(), {"answer": "Ответ"}).status_code, 403)
        self.assertEqual(Submission.objects.count(), 0)


class DemoDataTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        with patch.dict("os.environ", {"DEMO_PASSWORD": "Demo-Test-Strong-26"}):
            call_command("seed_demo", stdout=StringIO())

    def test_demo_records_are_valid(self):
        self.assertEqual(SchoolClass.objects.count(), 2)
        self.assertEqual(Task.objects.count(), 14)
        self.assertEqual(Submission.objects.count(), 7)
        for task in Task.objects.all():
            task.full_clean()
        for submission in Submission.objects.all():
            submission.full_clean()

    def test_repeated_seed_preserves_records_and_existing_passwords(self):
        password_hash = User.objects.get(username="student").password
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(User.objects.count(), 7)
        self.assertEqual(Task.objects.count(), 14)
        self.assertEqual(Submission.objects.count(), 7)
        self.assertEqual(User.objects.get(username="student").password, password_hash)
