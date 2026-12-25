from io import BytesIO, StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from openpyxl import load_workbook
from rest_framework.test import APITestCase

from .models import Grade, Lesson, Student, TeacherSubject


class CollegeTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("demo", stdout=StringIO())
        cls.dean = User.objects.create_user("dean")
        cls.dispatcher = User.objects.create_user("dispatcher")
        for user in [cls.dean, cls.dispatcher]:
            call_command("set_role", user.username, user.username, stdout=StringIO())
        cls.lesson = Lesson.objects.order_by("id").first()
        cls.scope = dict(semester=cls.lesson.semester_id, group=cls.lesson.group_id)
        cls.subject = cls.lesson.subject_id

    def setUp(self):
        self.client.force_authenticate(self.dean)

    def query(self, key, **args):
        result = self.client.get(f"/api/queries/{key}/", args)
        self.assertEqual(result.status_code, 200, result.content[:300])
        return result

    def test_djoser(self):
        self.client = self.client_class()
        self.assertEqual(self.client.get("/api/groups/").status_code, 401)
        data = {"username": "demo_user", "password": "Test-42-Example!"}
        response = self.client.post("/auth/users/", data, format="json")
        self.assertEqual(response.status_code, 201, response.content)
        token = self.client.post("/auth/token/login/", data).data["auth_token"]
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token)
        self.assertEqual(self.client.get("/auth/users/me/").data["username"], data["username"])
        self.assertEqual(self.client.get("/api/groups/").status_code, 403)
        self.assertEqual(self.client.post("/auth/token/logout/").status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)

    def test_roles_and_nesting(self):
        self.assertEqual(len(self.client.get("/api/groups/").data[0]["students"]), 2)
        self.assertEqual(len(self.client.get("/api/teachers/").data[0]["subjects"]), 2)
        self.assertEqual(self.client.post("/api/lessons/", {}).status_code, 403)
        self.client.force_authenticate(self.dispatcher)
        self.assertNotIn("students", self.client.get("/api/groups/").data[0])
        for url in ["students", "grades", "queries/statement", "queries/xlsx"]:
            self.assertEqual(self.client.get(f"/api/{url}/").status_code, 403)
        self.assertEqual(self.client.post("/api/teachers/", {}).status_code, 403)

    def test_five_queries(self):
        slot = self.query("slot", **self.scope, weekday=1, lesson_no=1)
        self.assertEqual(slot.data["subject_name"], "Математика")
        self.assertEqual(len(self.query("teachers", **self.scope).data), 2)
        self.assertEqual(len(self.query("groups", teacher=self.lesson.teacher_id,
                                        subject=self.subject).data), 2)
        day = self.query("day", **self.scope, weekday=1).data
        self.assertEqual([x["lesson_no"] for x in day], [1, 2, 3])
        self.assertEqual(self.query("counts").data, [{"course": 1, "students": 3},
                                                     {"course": 2, "students": 0}])
        self.assertEqual(self.query("counts", group=self.lesson.group_id).data[0]["students"], 2)
        self.assertEqual(self.client.get("/api/queries/day/").status_code, 400)

    def test_statement(self):
        reports = self.query("statement").data
        self.assertEqual(reports[0]["average"], 4)
        self.assertIsNone(reports[-1]["average"])
        self.assertEqual(len(reports[0]["subjects"]), 2)
        self.assertIn(None, reports[0]["students"][1]["marks"])
        book = load_workbook(BytesIO(self.query("xlsx").content))
        self.assertEqual(len(book.worksheets), 3)
        self.assertEqual(book.worksheets[0]["C8"].value, 4)
        self.assertEqual(book.worksheets[0]["B4"].value, "Студент")

    def test_batch_atomic(self):
        student = Student.objects.filter(group=self.lesson.group).first()
        outsider = Student.objects.exclude(group=self.lesson.group).first()
        grade = Grade.objects.get(student=student, subject_id=self.subject)
        rows = [{"student": student.pk, "mark": 2}]
        data = dict(self.scope, subject=self.subject, entries=rows)
        for bad in [rows[0], {"student": outsider.pk, "mark": 4},
                    {"student": student.pk, "mark": 6}]:
            rows.append(bad)
            self.assertEqual(self.client.post("/api/grades/batch/", data, format="json").status_code, 400)
            rows.pop()
            grade.refresh_from_db()
            self.assertEqual(grade.mark, 5)
        self.assertEqual(self.client.post("/api/grades/batch/", data, format="json").status_code, 200)
        grade.refresh_from_db()
        self.assertEqual(grade.mark, 2)

    def test_conflicts(self):
        self.client.force_authenticate(self.dispatcher)
        data = dict(self.scope, room=self.lesson.room_id, teacher=self.lesson.teacher_id,
                    subject=self.subject, weekday=1, lesson_no=1)
        other = Lesson.objects.get(teacher__home_room=None)
        for changes in [dict(room=other.room_id, teacher=other.teacher_id, subject=other.subject_id),
                        dict(room=other.room_id, group=Lesson.objects.last().group_id),
                        dict(teacher=other.teacher_id, subject=other.subject_id),
                        dict(lesson_no=0), dict(weekday=8),
                        dict(weekday=2, teacher=other.teacher_id)]:
            self.assertEqual(self.client.post("/api/lessons/", {**data, **changes}).status_code, 400)
        data["weekday"] = 3
        result = self.client.post("/api/lessons/", data)
        self.assertEqual(result.status_code, 201, result.data)
        url = f"/api/lessons/{result.data['id']}/"
        self.assertEqual(self.client.patch(url, {"weekday": 4}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(f"/api/lessons/{other.pk}/").status_code, 400)

    def test_constraints(self):
        term = self.lesson.semester
        self.assertEqual(self.client.post("/api/semesters/", {
            "starts_on": term.ends_on, "ends_on": term.ends_on}).status_code, 400)
        pair = TeacherSubject.objects.get(teacher=self.lesson.teacher, subject=self.lesson.subject)
        self.assertEqual(self.client.delete(f"/api/assignments/{pair.pk}/").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/teachers/{pair.teacher_id}/").status_code, 409)
        grade = Grade.objects.first()
        self.assertEqual(self.client.patch(f"/api/grades/{grade.pk}/", {"mark": 1}).status_code, 400)
        url = f"/api/students/{grade.student_id}/"
        self.assertEqual(self.client.delete(url).status_code, 400)
        self.assertEqual(self.client.delete(url + "?confirm=yes").status_code, 204)
        self.assertFalse(Grade.objects.filter(pk=grade.pk).exists())

