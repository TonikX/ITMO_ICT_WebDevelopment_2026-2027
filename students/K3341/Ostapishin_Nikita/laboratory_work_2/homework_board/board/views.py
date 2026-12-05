from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from .forms import GradeForm, SubmissionForm
from .models import Assignment, Classroom, Subject, Submission


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("assignments")
    return render(request, "form.html", {"form": form, "title": "Регистрация"})


@login_required
def assignments(request):
    tasks = Assignment.objects.all().order_by("-issued_at", "-id")
    if not request.user.is_staff:
        tasks = tasks.filter(classroom__students=request.user)
    search = request.GET.get("search", "")
    subject = request.GET.get("subject", "")
    if search:
        tasks = tasks.filter(Q(title__icontains=search) | Q(text__icontains=search))
    if subject.isdigit():
        tasks = tasks.filter(subject_id=subject)
    page = Paginator(tasks, 5).get_page(request.GET.get("page"))
    return render(
        request,
        "assignments.html",
        {
            "page": page,
            "subjects": Subject.objects.all(),
            "search": search,
            "subject": subject,
        },
    )


@login_required
def assignment_detail(request, pk):
    task = get_object_or_404(Assignment, pk=pk)
    if (
        not request.user.is_staff
        and not task.classroom.students.filter(pk=request.user.pk).exists()
    ):
        return HttpResponseForbidden("Это задание другого класса")
    answer = Submission.objects.filter(assignment=task, student=request.user).first()
    form = SubmissionForm(request.POST or None, instance=answer)
    if request.method == "POST" and not request.user.is_staff and form.is_valid():
        answer = form.save(commit=False)
        answer.assignment = task
        answer.student = request.user
        answer.grade = None
        answer.save()
        return redirect("assignment_detail", pk=pk)
    answers = task.submissions.all() if request.user.is_staff else []
    return render(
        request,
        "assignment.html",
        {
            "task": task,
            "answer": answer,
            "answers": answers,
            "form": form,
        },
    )


@login_required
def grade_submission(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden("Только для преподавателя")
    answer = get_object_or_404(Submission, pk=pk)
    form = GradeForm(request.POST or None, instance=answer)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("assignment_detail", pk=answer.assignment_id)
    return render(
        request, "form.html", {"form": form, "title": f"Оценка: {answer.student}"}
    )


@login_required
def gradebook(request):
    classes = (
        Classroom.objects.all() if request.user.is_staff else request.user.classes.all()
    )
    selected = request.GET.get("classroom", "")
    classroom = (
        classes.filter(pk=selected).first() if selected.isdigit() else classes.first()
    )
    tasks = Assignment.objects.filter(classroom=classroom).order_by("id")
    rows = []
    if classroom:
        grades = {}
        for answer in Submission.objects.filter(assignment__classroom=classroom):
            grades[answer.student_id, answer.assignment_id] = answer.grade
        for student in classroom.students.order_by("username"):
            marks = [grades.get((student.id, task.id)) for task in tasks]
            rows.append({"student": student, "marks": marks})
    return render(
        request,
        "gradebook.html",
        {
            "classes": classes,
            "classroom": classroom,
            "tasks": tasks,
            "rows": rows,
        },
    )
