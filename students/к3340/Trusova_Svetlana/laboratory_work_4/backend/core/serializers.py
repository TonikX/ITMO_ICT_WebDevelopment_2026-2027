from django.utils import timezone
from rest_framework import serializers as s

from .models import (Grade, Lesson, Room, Semester, Student, StudyGroup,
                     Subject, Teacher, TeacherSubject)


class RoomSerializer(s.ModelSerializer):
    class Meta:
        model = Room
        fields = "__all__"


class SubjectSerializer(s.ModelSerializer):
    class Meta:
        model = Subject
        fields = "__all__"


class TeacherSerializer(s.ModelSerializer):
    subjects = SubjectSerializer(many=True, read_only=True)

    class Meta:
        model = Teacher
        fields = "__all__"


class AssignmentSerializer(s.ModelSerializer):
    class Meta:
        model = TeacherSubject
        fields = "__all__"

    def validate(self, attrs):
        old = self.instance
        if old and any(getattr(old, key) != value for key, value in attrs.items()):
            check_assignment(old)
        return attrs


def check_assignment(pair):
    if Lesson.objects.filter(teacher=pair.teacher, subject=pair.subject).exists():
        raise s.ValidationError("Связь используется в расписании.")


class StudentSerializer(s.ModelSerializer):
    class Meta:
        model = Student
        fields = "__all__"

    def validate_group(self, group):
        if self.instance and group.pk != self.instance.group_id and self.instance.grades.exists():
            raise s.ValidationError("Перевод изменит ведомости. Сначала обработайте оценки.")
        return group


class GroupSerializer(s.ModelSerializer):
    course = s.IntegerField(min_value=1, max_value=32767)
    students = StudentSerializer(many=True, read_only=True)

    class Meta:
        model = StudyGroup
        fields = "__all__"


class SemesterSerializer(s.ModelSerializer):
    class Meta:
        model = Semester
        fields = "__all__"

    def validate(self, attrs):
        start = attrs.get("starts_on", getattr(self.instance, "starts_on", None))
        end = attrs.get("ends_on", getattr(self.instance, "ends_on", None))
        others = Semester.objects.exclude(pk=getattr(self.instance, "pk", None))
        if end < start or others.filter(starts_on__lte=end, ends_on__gte=start).exists():
            raise s.ValidationError("Проверьте порядок дат и пересечения семестров.")
        return attrs


def check_last_lesson(old, replacement=None):
    scope = dict(group=old.group, subject=old.subject, semester=old.semester)
    if replacement and all(replacement.get(k, v) == v for k, v in scope.items()):
        return
    if not Lesson.objects.filter(**scope).exclude(pk=old.pk).exists():
        if Grade.objects.filter(student__group=old.group, semester=old.semester,
                                subject=old.subject).exists():
            raise s.ValidationError("Последнее занятие связано с выставленными оценками.")


class LessonSerializer(s.ModelSerializer):
    weekday = s.IntegerField(min_value=1, max_value=7)
    lesson_no = s.IntegerField(min_value=1, max_value=32767)
    subject_name = s.CharField(source="subject.name", read_only=True)
    room_number = s.CharField(source="room.number", read_only=True)
    teacher_name = s.SerializerMethodField()

    def get_teacher_name(self, obj):
        return f"{obj.teacher.last_name} {obj.teacher.first_name}"

    class Meta:
        model = Lesson
        fields = "__all__"

    def validate(self, attrs):
        teacher = attrs.get("teacher", getattr(self.instance, "teacher", None))
        subject = attrs.get("subject", getattr(self.instance, "subject", None))
        if not TeacherSubject.objects.filter(teacher=teacher, subject=subject).exists():
            raise s.ValidationError("Дисциплина не закреплена за преподавателем.")
        if self.instance:
            check_last_lesson(self.instance, attrs)
        return attrs


def require_course(group, semester, subject):
    if not Lesson.objects.filter(group=group, semester=semester, subject=subject).exists():
        raise s.ValidationError("В расписании группы нет такой дисциплины в этом семестре.")


class GradeSerializer(s.ModelSerializer):
    mark = s.IntegerField(min_value=2, max_value=5)

    class Meta:
        model = Grade
        fields = "__all__"

    def validate(self, attrs):
        values = {k: attrs.get(k, getattr(self.instance, k, None))
                  for k in ("student", "semester", "subject")}
        require_course(values["student"].group, values["semester"], values["subject"])
        return attrs


class Entry(s.Serializer):
    student = s.PrimaryKeyRelatedField(queryset=Student.objects.all())
    mark = s.IntegerField(min_value=2, max_value=5)


class Batch(s.Serializer):
    group = s.PrimaryKeyRelatedField(queryset=StudyGroup.objects.all())
    semester = s.PrimaryKeyRelatedField(queryset=Semester.objects.all())
    subject = s.PrimaryKeyRelatedField(queryset=Subject.objects.all())
    entries = Entry(many=True, allow_empty=False)

    def validate(self, attrs):
        require_course(attrs["group"], attrs["semester"], attrs["subject"])
        students = [item["student"] for item in attrs["entries"]]
        if len(set(students)) != len(students) or any(
                student.group_id != attrs["group"].pk for student in students):
            raise s.ValidationError("Повтор студента или студент из другой группы.")
        return attrs

    def create(self, data):
        return [Grade.objects.update_or_create(
            semester=data["semester"], subject=data["subject"], student=row["student"],
            defaults={"mark": row["mark"]})[0] for row in data["entries"]]


class SemesterQuery(s.Serializer):
    semester = s.PrimaryKeyRelatedField(queryset=Semester.objects.all(), required=False)

    def validate(self, data):
        if "semester" not in data:
            today = timezone.localdate()
            data["semester"] = Semester.objects.filter(
                starts_on__lte=today, ends_on__gte=today).first()
            if not data["semester"]:
                raise s.ValidationError("Нет текущего семестра. Укажите semester.")
        return data


class GroupQuery(SemesterQuery):
    group = s.PrimaryKeyRelatedField(queryset=StudyGroup.objects.all())


class DayQuery(GroupQuery):
    weekday = s.IntegerField(min_value=1, max_value=7)


class SlotQuery(DayQuery):
    lesson_no = s.IntegerField(min_value=1, max_value=32767)


class TeachingQuery(SemesterQuery):
    teacher = s.PrimaryKeyRelatedField(queryset=Teacher.objects.all())
    subject = s.PrimaryKeyRelatedField(queryset=Subject.objects.all())


class CountQuery(s.Serializer):
    group = s.PrimaryKeyRelatedField(queryset=StudyGroup.objects.all(), required=False)
    course = s.IntegerField(min_value=1, required=False)


class ReportQuery(SemesterQuery):
    group = s.PrimaryKeyRelatedField(queryset=StudyGroup.objects.all(), required=False)
