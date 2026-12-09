from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from .forms import GradeForm, RegistrationForm, SubmissionForm
from .models import Assignment, SchoolClass, Subject, Submission, User


def page_context(request, queryset, size):
    params = request.GET.copy()
    params.pop("page", None)
    return {
        "page": Paginator(queryset, size).get_page(request.GET.get("page")),
        "query_string": params.urlencode(),
    }


def visible_assignments(user):
    assignments = Assignment.objects.select_related("subject", "teacher", "school_class")
    if user.is_staff:
        return assignments
    assignments = assignments.filter(issued_on__lte=timezone.localdate())
    if user.is_authenticated:
        assignments = assignments.filter(school_class_id=user.school_class_id)
    return assignments


def selected_id(request, field):
    value = request.GET.get(field, "")
    if value.isascii() and value.isdigit() and len(value) <= 18:
        return int(value)
    return None


def board(request):
    assignments = visible_assignments(request.user)
    q = request.GET.get("q", "").strip()
    subject_id = selected_id(request, "subject")
    status = request.GET.get("status", "")
    if q:
        assignments = assignments.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if subject_id:
        assignments = assignments.filter(subject_id=subject_id)
    if status == "open":
        assignments = assignments.filter(
            issued_on__lte=timezone.localdate(), due_on__gte=timezone.localdate(),
        )
    elif status == "late":
        assignments = assignments.filter(due_on__lt=timezone.localdate())
    return render(request, "homework/board.html", {
        **page_context(request, assignments, 6),
        "subjects": Subject.objects.all(), "subject_id": subject_id,
        "q": q, "status": status, "today": timezone.localdate(),
    })


@require_http_methods(["GET", "POST"])
def assignment_detail(request, pk):
    assignment = get_object_or_404(visible_assignments(request.user), pk=pk)
    is_student = request.user.is_authenticated and not request.user.is_staff
    submission = (
        assignment.submissions.filter(student=request.user).first() if is_student else None
    )
    can_submit = is_student and submission is None and assignment.accepts_submissions
    form = SubmissionForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not is_student or not assignment.accepts_submissions:
            raise PermissionDenied
        if submission:
            messages.info(request, "Ответ уже сдан.")
            return redirect("homework:assignment", pk=pk)
        if form.is_valid():
            try:
                with transaction.atomic():
                    Submission.objects.create(
                        assignment=assignment, student=request.user,
                        answer=form.cleaned_data["answer"],
                    )
            except IntegrityError:
                if not assignment.submissions.filter(student=request.user).exists():
                    raise
                messages.info(request, "Ответ уже сдан.")
            else:
                messages.success(request, "Ответ сохранён.")
            return redirect("homework:assignment", pk=pk)
    return render(request, "homework/assignment.html", {
        "assignment": assignment, "submission": submission,
        "can_submit": can_submit, "form": form,
        "today": timezone.localdate(),
    })


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("homework:board")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("homework:board")
    return render(request, "homework/register.html", {"form": form})


@require_POST
def sign_out(request):
    logout(request)
    return redirect("homework:board")


@login_required
def journal(request):
    user = request.user
    classes = SchoolClass.objects.all() if user.is_staff else SchoolClass.objects.filter(
        pk=user.school_class_id
    )
    class_id = selected_id(request, "school_class") if user.is_staff else user.school_class_id
    school_class = get_object_or_404(classes, pk=class_id) if class_id else classes.first()
    students = User.objects.filter(
        school_class=school_class, is_staff=False, is_active=True,
    ) if school_class else User.objects.none()
    q = request.GET.get("q", "").strip()
    if q:
        for term in q.split():
            students = students.filter(
                Q(first_name__icontains=term) | Q(last_name__icontains=term) |
                Q(username__icontains=term)
            )
    context = page_context(request, students.order_by("last_name", "first_name", "pk"), 10)
    assignments = visible_assignments(user).filter(school_class=school_class)
    subject_id = selected_id(request, "subject")
    if subject_id:
        assignments = assignments.filter(subject_id=subject_id)
    columns = list(assignments.order_by("issued_on", "pk"))
    grades = {
        (answer.student_id, answer.assignment_id): answer.grade
        for answer in Submission.objects.filter(
            student__in=context["page"].object_list,
            assignment__in=columns, grade__isnull=False,
        )
    }
    rows = [
        (student.display_name, [grades.get((student.pk, assignment.pk)) for assignment in columns])
        for student in context["page"]
    ]
    return render(request, "homework/journal.html", {
        **context, "rows": rows, "columns": columns, "classes": classes,
        "school_class": school_class, "subjects": Subject.objects.all(),
        "subject_id": subject_id, "q": q,
    })


def teacher_submissions(user):
    if not user.is_staff:
        raise PermissionDenied
    submissions = Submission.objects.select_related("student", "assignment__subject")
    return submissions if user.is_superuser else submissions.filter(assignment__teacher=user)


@login_required
def review_queue(request):
    submissions = teacher_submissions(request.user)
    assignment_id = selected_id(request, "assignment")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()
    if assignment_id:
        submissions = submissions.filter(assignment_id=assignment_id)
    if status in {"pending", "graded"}:
        submissions = submissions.filter(grade__isnull=status == "pending")
    for term in q.split():
        submissions = submissions.filter(
            Q(student__last_name__icontains=term) | Q(student__first_name__icontains=term) |
            Q(assignment__title__icontains=term)
        )
    return render(request, "homework/review_queue.html", {
        **page_context(request, submissions, 10),
        "q": q, "assignment_id": assignment_id, "status": status,
    })


@login_required
@require_http_methods(["GET", "POST"])
def grade_submission(request, pk):
    submission = get_object_or_404(teacher_submissions(request.user), pk=pk)
    form = GradeForm(request.POST if request.method == "POST" else None, instance=submission)
    if request.method == "POST" and form.is_valid():
        graded = form.save(commit=False)
        graded.save(update_fields=["grade"])
        messages.success(request, "Оценка сохранена в журнале.")
        return redirect("homework:review_queue")
    return render(request, "homework/grade.html", {"form": form, "submission": submission})
