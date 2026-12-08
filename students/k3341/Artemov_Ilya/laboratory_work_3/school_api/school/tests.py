from concurrent.futures import ThreadPoolExecutor
from datetime import date
from secrets import token_urlsafe
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import close_old_connections
from django.test import TransactionTestCase
from rest_framework.test import APIClient, APITestCase

from .models import (
    Classroom, Enrollment, Lesson, Quarter, QuarterGrade, SchoolClass,
    Student, Subject, Teacher, TeachingAssignment,
)


class SchoolAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)
        cls.user = get_user_model().objects.create_user(username="school-test")
        cls.quarter = Quarter.objects.get(academic_year=2026, number=2)
        cls.group = SchoolClass.objects.get(label="7А", academic_year=2026)
        cls.other_group = SchoolClass.objects.get(label="7Б", academic_year=2026)
        cls.empty_group = SchoolClass.objects.get(label="8А", academic_year=2026)
        cls.teacher = Teacher.objects.get(last_name="Иванова")
        cls.similar = Teacher.objects.get(last_name="Сидоров")
        cls.substitute = Teacher.objects.get(last_name="Смирнов")
        cls.russian_teacher = Teacher.objects.get(last_name="Петрова")

    def setUp(self):
        self.client.force_authenticate(self.user)

    def assignment(self, group, subject):
        return TeachingAssignment.objects.get(school_class=group, subject__name=subject, quarter=self.quarter)

    def test_djoser_registration_token_current_user_and_logout(self):
        client = APIClient()
        self.assertEqual(client.get("/api/teachers/").status_code, 401)
        password = token_urlsafe(24)
        body = {"username": "new-secretary", "password": password, "re_password": password}
        self.assertEqual(client.post("/auth/users/", body, format="json").status_code, 201)
        user = get_user_model().objects.get(username=body["username"])
        self.assertNotEqual(user.password, body["password"])
        self.assertTrue(user.check_password(body["password"]))
        response = client.post("/auth/token/login/", {"username": body["username"], "password": body["password"]})
        self.assertEqual(response.status_code, 200, response.data)
        client.credentials(HTTP_AUTHORIZATION=f"Token {response.data['auth_token']}")
        self.assertEqual(client.get("/auth/users/me/").data["username"], body["username"])
        self.assertEqual(client.get("/api/teachers/").status_code, 200)
        self.assertEqual(client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(client.get("/api/teachers/").status_code, 401)
        client.credentials()
        mismatch = {**body, "username": "bad-password", "re_password": password + "!"}
        self.assertEqual(client.post("/auth/users/", mismatch, format="json").status_code, 400)

    def test_all_ten_resources_support_crud(self):
        created = {}
        payloads = [
            ("quarters", lambda: {"academic_year": 2027, "number": 1, "starts_on": "2027-09-01", "ends_on": "2027-10-25"}, {"ends_on": "2027-10-26"}),
            ("classrooms", lambda: {"number": "999", "kind": "basic"}, {"kind": "profile"}),
            ("teachers", lambda: {"last_name": "Новый", "first_name": "Учитель"}, {"qualification": "первая категория"}),
            ("students", lambda: {"last_name": "Новый", "first_name": "Ученик", "sex": "m"}, {"first_name": "Иван"}),
            ("subjects", lambda: {"name": "Физика"}, {"name": "Химия"}),
            ("classes", lambda: {"label": "9А", "academic_year": 2027, "class_teacher": created["teachers"]}, {"label": "9Б"}),
            ("teaching-assignments", lambda: {"school_class": created["classes"], "subject": created["subjects"], "quarter": created["quarters"], "teacher": created["teachers"]}, {"teacher": self.similar.pk}),
            ("enrollments", lambda: {"student": created["students"], "school_class": created["classes"], "quarter": created["quarters"]}, {}),
            ("lessons", lambda: {"teaching_assignment": created["teaching-assignments"], "classroom": created["classrooms"], "actual_teacher": created["teachers"], "weekday": 1, "lesson_number": 1}, {"lesson_number": 2}),
            ("grades", lambda: {"enrollment": created["enrollments"], "teaching_assignment": created["teaching-assignments"], "value": 4}, {"value": 5}),
        ]
        for resource, payload, changes in payloads:
            with self.subTest(resource=resource):
                response = self.client.post(f"/api/{resource}/", payload(), format="json")
                self.assertEqual(response.status_code, 201, response.data)
                created[resource] = response.data["id"]
                url = f"/api/{resource}/{response.data['id']}/"
                self.assertEqual(self.client.get(f"/api/{resource}/").status_code, 200)
                self.assertEqual(self.client.get(url).status_code, 200)
                response = self.client.patch(url, changes, format="json")
                self.assertEqual(response.status_code, 200, response.data)
                self.assertEqual(self.client.put(url, response.data, format="json").status_code, 200)
        for resource in reversed(created):
            url = f"/api/{resource}/{created[resource]}/"
            response = self.client.delete(url)
            self.assertEqual(response.status_code, 204, (resource, getattr(response, "data", None)))
            self.assertEqual(self.client.get(url).status_code, 404)

    def test_nested_one_to_many_and_many_to_many(self):
        response = self.client.get(f"/api/classes/{self.group.pk}/students/", {"quarter": self.quarter.pk})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(len(response.data["enrollments"]), 3)
        self.assertIn("last_name", response.data["enrollments"][0]["student"])
        response = self.client.get(f"/api/teachers/{self.teacher.pk}/subjects/", {"quarter": self.quarter.pk})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual({s["name"] for s in response.data["subjects"]}, {"Информатика", "Математика"})
        self.assertEqual(len(response.data["assignments"]), 3)
        self.assertIn("name", response.data["assignments"][0]["subject"])

    def test_five_analytics_queries(self):
        params = {"quarter": self.quarter.pk, "school_class": self.group.pk, "weekday": 1, "lesson_number": 2}
        response = self.client.get("/api/analytics/lesson/", params)
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["teaching_assignment"]["subject"]["name"], "Информатика")
        self.assertEqual(response.data["effective_teacher"]["id"], self.substitute.pk)
        response = self.client.get("/api/analytics/subject-teachers/", params)
        self.assertEqual({s["name"]: s["teacher_count"] for s in response.data["subjects"]}, {
            "Информатика": 2, "Математика": 2, "Русский язык": 1,
        })
        response = self.client.get("/api/analytics/similar-teachers/", params)
        self.assertEqual([t["id"] for t in response.data["teachers"]], [self.similar.pk])
        response = self.client.get("/api/analytics/class-students/", params)
        counts = {row["label"]: (row["boys"], row["girls"]) for row in response.data["classes"]}
        self.assertEqual(counts, {"7А": (2, 1), "7Б": (1, 2), "8А": (0, 0)})
        self.assertEqual(self.client.get("/api/analytics/classrooms/").data, {"basic": 2, "profile": 2, "total": 4})

    def test_similar_teachers_requires_the_entire_subject_set(self):
        subject = Subject.objects.create(name="Физика")
        TeachingAssignment.objects.create(school_class=self.empty_group, quarter=self.quarter,
                                          subject=subject, teacher=self.similar)
        response = self.client.get("/api/analytics/similar-teachers/", {
            "quarter": self.quarter.pk, "school_class": self.group.pk,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["teachers"], [])

    def test_performance_averages_counts_and_pdf(self):
        params = {"quarter": self.quarter.pk}
        response = self.client.get(f"/api/classes/{self.group.pk}/performance/", params)
        self.assertEqual(response.status_code, 200, response.data)
        data = response.data
        self.assertEqual(data["student_count"], 3)
        self.assertEqual(data["grade_count"], 9)
        self.assertEqual(data["overall_average"], 4.11)
        self.assertEqual(data["school_class"]["class_teacher"]["id"], self.teacher.pk)
        self.assertEqual({s["name"]: s["average"] for s in data["subjects"]}, {
            "Математика": 4, "Информатика": 4.67, "Русский язык": 3.67,
        })
        other = self.client.get(f"/api/classes/{self.other_group.pk}/performance/", params).data
        self.assertEqual(other["student_count"], 3)
        self.assertEqual(other["grade_count"], 7)
        self.assertEqual(sum(value is None for s in other["students"] for value in s["grades"].values()), 2)
        empty = self.client.get(f"/api/classes/{self.empty_group.pk}/performance/", params).data
        self.assertEqual(empty["student_count"], 0)
        self.assertIsNone(empty["overall_average"])
        self.assertIsNone(empty["subjects"][0]["average"])
        pdf = self.client.get(f"/api/classes/{self.group.pk}/performance/pdf/", params)
        self.assertEqual(pdf.status_code, 200)
        self.assertEqual(pdf["Content-Type"], "application/pdf")
        self.assertTrue(pdf.content.startswith(b"%PDF-"))

    def test_grade_range_and_class_quarter_consistency(self):
        grade = QuarterGrade.objects.filter(enrollment__school_class=self.group).first()
        url = f"/api/grades/{grade.pk}/"
        for value in (1, 6):
            self.assertEqual(self.client.patch(url, {"value": value}, format="json").status_code, 400)
        bad_assignment = self.assignment(self.other_group, "Математика")
        self.assertEqual(self.client.patch(url, {"teaching_assignment": bad_assignment.pk}, format="json").status_code, 400)
        response = self.client.patch(f"/api/enrollments/{grade.enrollment_id}/", {
            "school_class": self.other_group.pk,
        }, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        info = self.assignment(self.group, "Информатика")
        response = self.client.patch(f"/api/teaching-assignments/{info.pk}/", {
            "school_class": self.empty_group.pk,
        }, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        self.assertEqual(self.client.patch(f"/api/classes/{self.group.pk}/", {"academic_year": 2027}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(f"/api/quarters/{self.quarter.pk}/", {"academic_year": 2027}, format="json").status_code, 400)
        grade.refresh_from_db()
        self.assertNotEqual(grade.teaching_assignment_id, bad_assignment.pk)

    def test_schedule_conflicts_and_substitute(self):
        room = Classroom.objects.get(number="202")
        math = self.assignment(self.empty_group, "Математика")
        info = self.assignment(self.group, "Информатика")
        for body in [
            {"teaching_assignment": info.pk, "classroom": room.pk, "actual_teacher": self.substitute.pk, "weekday": 1, "lesson_number": 1},
            {"teaching_assignment": math.pk, "classroom": Classroom.objects.get(number="101").pk, "weekday": 1, "lesson_number": 1},
            {"teaching_assignment": math.pk, "classroom": room.pk, "actual_teacher": self.similar.pk, "weekday": 1, "lesson_number": 3},
        ]:
            response = self.client.post("/api/lessons/", body, format="json")
            self.assertEqual(response.status_code, 400, response.data)
        response = self.client.post("/api/lessons/", {
            "teaching_assignment": math.pk, "classroom": room.pk, "weekday": 1, "lesson_number": 2,
        }, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        original = self.assignment(self.group, "Математика")
        response = self.client.patch(f"/api/teaching-assignments/{original.pk}/", {
            "teacher": self.russian_teacher.pk,
        }, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        original.refresh_from_db()
        self.assertEqual(original.teacher_id, self.teacher.pk)

    def test_removing_a_substitute_cannot_create_a_double_booking(self):
        math = self.assignment(self.empty_group, "Математика")
        Lesson.objects.create(teaching_assignment=math, classroom=Classroom.objects.get(number="202"),
                              weekday=1, lesson_number=2)
        response = self.client.delete(f"/api/teachers/{self.substitute.pk}/")
        self.assertEqual(response.status_code, 400, response.data)
        self.assertTrue(Teacher.objects.filter(pk=self.substitute.pk).exists())
        self.assertEqual(Lesson.objects.get(teaching_assignment=self.assignment(self.group, "Информатика")).actual_teacher_id,
                         self.substitute.pk)

    def test_current_quarter_and_invalid_query_parameters(self):
        with patch("school.queries.timezone.localdate", return_value=date(2026, 11, 22)):
            self.assertEqual(self.client.get("/api/analytics/class-students/").data["quarter"]["id"], self.quarter.pk)
        with patch("school.queries.timezone.localdate", return_value=date(2026, 8, 1)):
            self.assertEqual(self.client.get("/api/analytics/class-students/").status_code, 400)
        for params in ({"quarter": "abc"}, {"quarter": -1}):
            self.assertEqual(self.client.get("/api/analytics/subject-teachers/", params).status_code, 400)
        self.assertEqual(self.client.get("/api/analytics/lesson/", {"weekday": 9}).status_code, 400)
        self.assertEqual(self.client.get("/api/analytics/lesson/", {
            "school_class": self.group.pk, "quarter": self.quarter.pk, "weekday": 7, "lesson_number": 9,
        }).status_code, 404)

    def test_quarter_overlap_duplicates_and_related_deletion(self):
        overlap = {"academic_year": 2026, "number": 3, "starts_on": "2026-12-01", "ends_on": "2027-02-01"}
        self.assertEqual(self.client.post("/api/quarters/", overlap, format="json").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/classrooms/{Classroom.objects.get(number='101').pk}/").status_code, 400)
        pupil = Student.objects.get(last_name="Орлов")
        self.assertEqual(self.client.delete(f"/api/students/{pupil.pk}/").status_code, 204)
        self.assertFalse(Enrollment.objects.filter(student_id=pupil.pk).exists())
        self.assertEqual(QuarterGrade.objects.count(), 13)
        before = QuarterGrade.objects.count()
        self.assertEqual(self.client.delete(f"/api/teachers/{self.teacher.pk}/").status_code, 204)
        self.group.refresh_from_db()
        self.assertIsNone(self.group.class_teacher_id)
        self.assertIsNone(self.assignment(self.group, "Математика").teacher_id)
        self.assertEqual(QuarterGrade.objects.count(), before)

    def test_demo_can_be_run_twice(self):
        models = (Classroom, Teacher, Subject, SchoolClass, Quarter, Student,
                  TeachingAssignment, Enrollment, Lesson, QuarterGrade)
        before = [model.objects.count() for model in models]
        call_command("seed_demo", verbosity=0)
        self.assertEqual(before, [model.objects.count() for model in models])


class ConcurrentScheduleTests(TransactionTestCase):
    def test_simultaneous_requests_cannot_book_the_same_class_slot(self):
        call_command("seed_demo", verbosity=0)
        user = get_user_model().objects.create_user(username="concurrent-test")
        quarter = Quarter.objects.get(academic_year=2026, number=2)
        assignment = TeachingAssignment.objects.get(school_class__label="7А", subject__name="Математика", quarter=quarter)
        rooms = list(Classroom.objects.values_list("pk", flat=True))[:2]
        barrier = Barrier(2)

        def request(room):
            close_old_connections()
            try:
                client = APIClient()
                client.force_authenticate(user)
                barrier.wait(timeout=10)
                response = client.post("/api/lessons/", {
                    "teaching_assignment": assignment.pk, "classroom": room, "weekday": 2, "lesson_number": 5,
                }, format="json")
                return response.status_code
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(request, rooms))
        self.assertEqual(sorted(statuses), [201, 400])
        self.assertEqual(Lesson.objects.filter(teaching_assignment=assignment, weekday=2, lesson_number=5).count(), 1)
