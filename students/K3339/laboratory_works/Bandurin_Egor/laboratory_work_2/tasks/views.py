from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import GradeForm, SignUpForm, SubmissionForm, TaskForm
from .models import SchoolClass, Subject, Submission, Task, User


def teacher_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


def paginate(request, objects, per_page=6):
    return Paginator(objects, per_page).get_page(request.GET.get("page"))


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("tasks:list")
    form = SignUpForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Аккаунт создан. Задания вашего класса уже на доске.")
        return redirect("tasks:list")
    return render(request, "tasks/form.html", {"form": form, "page_title": "Регистрация ученика", "submit_label": "Создать аккаунт", "is_auth_form": True})


@login_required
def task_list(request):
    tasks = Task.objects.visible_to(request.user).select_related("subject", "teacher", "school_class")
    search = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "")
    group = request.GET.get("group", "")
    status = request.GET.get("status", "")
    if search:
        tasks = tasks.filter(Q(title__icontains=search) | Q(text__icontains=search) | Q(subject__name__icontains=search) | Q(teacher__last_name__icontains=search))
    if subject.isdecimal():
        tasks = tasks.filter(subject_id=subject)
    if request.user.is_staff and group.isdecimal():
        tasks = tasks.filter(school_class_id=group)
    if status == "open":
        tasks = tasks.filter(due_at__gte=timezone.now())
    elif status == "closed":
        tasks = tasks.filter(due_at__lt=timezone.now())
    done_ids = set(Submission.objects.filter(student=request.user).values_list("task_id", flat=True))
    return render(request, "tasks/list.html", {
        "page": paginate(request, tasks), "subjects": Subject.objects.all(), "classes": SchoolClass.objects.all(),
        "search": search, "subject": subject, "group": group, "status": status, "done_ids": done_ids,
    })


@login_required
@require_http_methods(["GET", "POST"])
def task_detail(request, pk):
    task = get_object_or_404(Task.objects.visible_to(request.user).select_related("subject", "teacher", "school_class"), pk=pk)
    own = Submission.objects.filter(task=task, student=request.user).first()
    form = SubmissionForm(request.POST if request.method == "POST" else None, instance=Submission(task=task, student=request.user))
    if request.method == "POST":
        if request.user.is_staff:
            raise PermissionDenied
        if own:
            messages.info(request, "Ответ уже отправлен. Его можно посмотреть ниже.")
            return redirect(task)
        if form.is_valid():
            _, created = Submission.objects.get_or_create(task=task, student=request.user, defaults={"answer": form.cleaned_data["answer"]})
            messages.success(request, "Ответ отправлен учителю." if created else "Ответ уже отправлен.")
            return redirect(task)
    can_manage = request.user.is_staff and (request.user.is_superuser or task.teacher_id == request.user.pk)
    return render(request, "tasks/detail.html", {"task": task, "own": own, "form": form, "can_manage": can_manage})


@teacher_required
@require_http_methods(["GET", "POST"])
def task_edit(request, pk=None):
    objects = Task.objects.all() if request.user.is_superuser else Task.objects.filter(teacher=request.user)
    task = get_object_or_404(objects, pk=pk) if pk else Task(teacher=request.user)
    form = TaskForm(request.POST if request.method == "POST" else None, instance=task)
    if request.method == "POST" and form.is_valid():
        task = form.save()
        messages.success(request, "Задание сохранено.")
        return redirect(task)
    return render(request, "tasks/form.html", {"form": form, "page_title": "Редактировать задание" if pk else "Новое задание", "submit_label": "Сохранить задание"})


@login_required
def my_submissions(request):
    objects = Submission.objects.filter(student=request.user).select_related("task", "task__subject")
    return render(request, "tasks/submissions.html", {"page": paginate(request, objects), "page_title": "Мои ответы", "is_review": False})


@teacher_required
def review(request):
    objects = Submission.objects.visible_to(request.user).select_related("task", "task__subject", "student", "student__school_class")
    status = request.GET.get("status", "pending")
    selected_task = request.GET.get("task", "")
    search = request.GET.get("q", "").strip()
    if status == "pending":
        objects = objects.filter(mark__isnull=True)
    elif status == "graded":
        objects = objects.filter(mark__isnull=False)
    if selected_task.isdecimal():
        objects = objects.filter(task_id=selected_task)
    if search:
        objects = objects.filter(Q(student__last_name__icontains=search) | Q(student__first_name__icontains=search) | Q(task__title__icontains=search))
    return render(request, "tasks/submissions.html", {
        "page": paginate(request, objects), "page_title": "Проверка ответов", "is_review": True,
        "status": status, "search": search, "selected_task": selected_task,
    })


@login_required
def submission_detail(request, pk):
    submission = get_object_or_404(Submission.objects.visible_to(request.user).select_related("task", "task__subject", "student", "graded_by"), pk=pk)
    return render(request, "tasks/submission.html", {"submission": submission})


@teacher_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def grade(request, pk):
    objects = Submission.objects.visible_to(request.user).select_related("task", "task__subject", "student")
    if request.method == "POST":
        objects = objects.select_for_update()
    submission = get_object_or_404(objects, pk=pk)
    form = GradeForm(request.POST if request.method == "POST" else None, instance=submission)
    if request.method == "POST" and form.is_valid():
        submission = form.save(commit=False)
        submission.graded_by = request.user
        submission.graded_at = timezone.now()
        submission.full_clean()
        submission.save(update_fields=["mark", "feedback", "graded_by", "graded_at"])
        messages.success(request, "Оценка сохранена в журнале.")
        return redirect(submission)
    return render(request, "tasks/grade.html", {"submission": submission, "form": form})


@login_required
def gradebook(request):
    classes = SchoolClass.objects.all()
    selected = request.GET.get("group", "")
    if request.user.is_staff:
        school_class = get_object_or_404(classes, pk=selected) if selected.isdecimal() else classes.first()
    else:
        school_class = request.user.school_class
    tasks = Task.objects.visible_to(request.user).filter(school_class=school_class).select_related("subject") if school_class else Task.objects.none()
    subject = request.GET.get("subject", "")
    if subject.isdecimal():
        tasks = tasks.filter(subject_id=subject)
    tasks = list(tasks.order_by("issued_at", "pk"))
    students = User.objects.filter(school_class=school_class, is_staff=False, is_active=True) if school_class else User.objects.none()
    page = paginate(request, students, per_page=10)
    submissions = Submission.objects.filter(student__in=page.object_list, task__in=tasks).select_related("task")
    lookup = {(item.student_id, item.task_id): item for item in submissions}
    rows = []
    for student in page:
        cells = []
        marks = []
        for task in tasks:
            item = lookup.get((student.pk, task.pk))
            can_open = item and (item.student_id == request.user.pk or (request.user.is_staff and (request.user.is_superuser or task.teacher_id == request.user.pk)))
            cells.append({"submission": item, "can_open": can_open})
            if item and item.final_mark is not None:
                marks.append(item.final_mark)
        rows.append({"student": student, "cells": cells, "average": round(sum(marks) / len(marks), 2) if marks else None})
    return render(request, "tasks/gradebook.html", {
        "classes": classes, "school_class": school_class, "tasks": tasks, "rows": rows, "page": page,
        "subjects": Subject.objects.all(), "subject": subject,
    })
