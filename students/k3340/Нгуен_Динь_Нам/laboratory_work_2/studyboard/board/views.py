from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import GradeForm, RegisterForm, SubmissionForm
from .models import Assignment, Subject, Submission
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from functools import wraps

def visible_assignments(user):
    query = Assignment.objects.select_related("subject", "teacher")

    if not user.is_staff:
        query = query.filter(issued_at__lte=timezone.now())

    return query

def register(request):
    if request.user.is_authenticated:
        return redirect("assignment_list")

    form = RegisterForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)

        user.is_staff = False
        user.is_superuser = False
        user.save()

        login(request, user)
        messages.success(
            request,
            "Учётная запись создана. Добро пожаловать в TStudy!",
        )
        return redirect("assignment_list")

    return render(
        request,
        "registration/register.html",
        {"form": form},
    )

@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def assignment_list(request):
    query = visible_assignments(request.user)
    q = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "")
    period = request.GET.get("period", "")

    if q:
        query = query.filter(
            Q(title__icontains=q)
            | Q(description__icontains=q)
            | Q(subject__name__icontains=q)
        )

    if subject.isdigit():
        query = query.filter(subject_id=int(subject))

    now = timezone.now()

    if period == "open":
        query = query.filter(deadline__gte=now)
    elif period == "overdue":
        query = query.filter(deadline__lt=now)

    query = query.order_by("deadline", "pk")
    page_obj = Paginator(query, 8).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(
        request,
        "board/assignment_list.html",
        {
            "page_obj": page_obj,
            "subjects": Subject.objects.all(),
            "q": q,
            "subject": subject,
            "period": period,
            "filter_query": params.urlencode(),
        },
    )

@login_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(
        visible_assignments(request.user),
        pk=pk,
    )

    submission = None

    if not request.user.is_staff:
        submission = (
            Submission.objects
            .select_related("graded_by")
            .filter(
                assignment=assignment,
                student=request.user,
            )
            .first()
        )

    return render(
        request,
        "board/assignment_detail.html",
        {
            "assignment": assignment,
            "submission": submission,
            "submission_count": (
                assignment.submissions.count()
                if request.user.is_staff else None
            ),
        },
    )
    
@login_required
def submit_assignment(request, pk):
    if request.user.is_staff:
        raise PermissionDenied(
            "Отправка работы доступна только ученикам."
        )

    assignment = get_object_or_404(
        visible_assignments(request.user),
        pk=pk,
    )

    existing = Submission.objects.filter(
        assignment=assignment,
        student=request.user,
    ).first()

    if existing is not None and existing.grade is not None:
        if request.method == "POST":
            raise PermissionDenied(
                "Проверенную работу нельзя изменить."
            )

        messages.info(request, "Эта работа уже проверена.")
        return redirect("assignment_detail", pk=pk)

    form = SubmissionForm(instance=existing)

    if request.method == "POST":
        with transaction.atomic():
            assignment = (
                Assignment.objects
                .select_for_update()
                .get(pk=pk)
            )

            if assignment.issued_at > timezone.now():
                raise Http404

            existing = (
                Submission.objects
                .select_for_update()
                .filter(
                    assignment=assignment,
                    student=request.user,
                )
                .first()
            )

            if existing is not None and existing.grade is not None:
                raise PermissionDenied(
                    "Проверенную работу нельзя изменить."
                )

            instance = existing or Submission(
                assignment=assignment,
                student=request.user,
            )

            form = SubmissionForm(
                request.POST,
                instance=instance,
            )

            if form.is_valid():
                submission = form.save(commit=False)
                submission.submitted_at = timezone.now()
                submission.save()

                messages.success(
                    request,
                    "Работа отправлена на проверку.",
                )
                return redirect("assignment_detail", pk=pk)

    return render(
        request,
        "board/submit.html",
        {
            "assignment": assignment,
            "form": form,
            "existing": existing,
        },
    )
    
@login_required
def gradebook(request):
    students = (
        get_user_model().objects
        .filter(is_staff=False, is_active=True)
        .order_by("last_name", "first_name", "username")
    )

    q = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "")

    if q:
        students = students.filter(
            Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(username__icontains=q)
        )

    assignments = visible_assignments(request.user).order_by(
        "subject__name", "deadline", "pk"
    )

    if subject.isdigit():
        assignments = assignments.filter(subject_id=int(subject))

    assignments = list(assignments)

    page_obj = Paginator(students, 8).get_page(
        request.GET.get("page")
    )
    page_students = list(page_obj.object_list)

    submissions = Submission.objects.filter(
        student__in=page_students,
        assignment__in=assignments,
    )

    by_pair = {
        (work.student_id, work.assignment_id): work
        for work in submissions
    }

    rows = []

    for student in page_students:
        cells = [
            by_pair.get((student.pk, assignment.pk))
            for assignment in assignments
        ]
        rows.append({
            "student": student,
            "cells": cells,
        })

    params = request.GET.copy()
    params.pop("page", None)

    return render(
        request,
        "board/gradebook.html",
        {
            "rows": rows,
            "page_obj": page_obj,
            "assignments": assignments,
            "subjects": Subject.objects.all(),
            "q": q,
            "subject": subject,
            "filter_query": params.urlencode(),
            "column_count": max(len(assignments), 1) + 1,
        },
    )
    
def teacher_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied(
                "Это действие доступно только преподавателю."
            )

        return view(request, *args, **kwargs)

    return wrapped

@teacher_required
def submission_queue(request):
    query = (
        Submission.objects
        .select_related("student", "assignment__subject")
        .order_by("-submitted_at", "-pk")
    )

    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "all")
    assignment = request.GET.get("assignment", "")

    if q:
        query = query.filter(
            Q(student__first_name__icontains=q)
            | Q(student__last_name__icontains=q)
            | Q(student__username__icontains=q)
            | Q(assignment__title__icontains=q)
        )

    if status == "pending":
        query = query.filter(grade__isnull=True)
    elif status == "graded":
        query = query.filter(grade__isnull=False)

    if assignment.isdigit():
        query = query.filter(assignment_id=int(assignment))

    page_obj = Paginator(query, 8).get_page(
        request.GET.get("page")
    )

    params = request.GET.copy()
    params.pop("page", None)

    return render(
        request,
        "board/submission_queue.html",
        {
            "page_obj": page_obj,
            "assignments": Assignment.objects.all(),
            "q": q,
            "status": status,
            "assignment": assignment,
            "filter_query": params.urlencode(),
        },
    )

@teacher_required
def grade_submission(request, pk):
    submission = get_object_or_404(
        Submission.objects.select_related(
            "student", "assignment__subject"
        ),
        pk=pk,
    )

    form = GradeForm(instance=submission)

    if request.method == "POST":
        with transaction.atomic():
            submission = get_object_or_404(
                Submission.objects.select_for_update(),
                pk=pk,
            )

            form = GradeForm(
                request.POST,
                instance=submission,
            )

            if form.is_valid():
                work = form.save(commit=False)
                work.graded_by = request.user
                work.graded_at = timezone.now()

                work.save(update_fields=[
                    "grade",
                    "feedback",
                    "graded_by",
                    "graded_at",
                ])

                messages.success(request, "Оценка сохранена.")
                return redirect("submission_queue")

    return render(
        request,
        "board/grade.html",
        {
            "submission": submission,
            "form": form,
        },
    )