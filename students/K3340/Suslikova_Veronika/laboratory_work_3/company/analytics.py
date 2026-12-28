"""Аналитические (агрегационные) запросы. Все эндпоинты — только GET."""
from django.db.models import Avg, Count, Exists, OuterRef, Q, Subquery
from django.db.models.functions import Round
from django.urls import path
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import Customer, Department, Employee, Project, Task, TaskAssignment
from .permissions import OFFICIAL, IsAdminOrDepartmentManager, is_admin, manages_department


@api_view(["GET"])
def project_progress(request):
    """1. Сколько заданий в каждом проекте и сколько из них выполнено."""
    user = request.user
    projects = Project.objects.all()
    if not (is_admin(user) or manages_department(user)):
        visible = Project.objects.filter(
            Q(customer__user=user)
            | Q(contracts__employee__user=user, contracts__status__in=OFFICIAL)
        )
        projects = projects.filter(pk__in=visible.values("pk"))

    def has(*statuses):
        return Exists(TaskAssignment.objects.filter(task=OuterRef("pk"), status__in=statuses))

    done = Task.objects.filter(
        Q(actual_end_date__isnull=False)
        | (Q(has("completed")) & ~Q(has("in_progress", "suspended")))
    )
    rows = projects.annotate(
        tasks_total=Count("tasks"),
        tasks_done=Count("tasks", filter=Q(tasks__in=done.values("pk"))),
    ).order_by("pk")
    return Response(rows.values("id", "name", "tasks_total", "tasks_done"))


@api_view(["GET"])
@permission_classes([IsAdminOrDepartmentManager])
def employee_workload(request):
    """2. Число активных договоров и заданий у каждого работающего сотрудника."""
    employees = Employee.objects.filter(end_date__isnull=True)
    if not is_admin(request.user):
        employees = employees.filter(department__manager=request.user)
    active = Q(project_contracts__status="in_progress")
    rows = employees.annotate(
        active_projects=Count("project_contracts", filter=active, distinct=True),
        active_tasks=Count(
            "project_contracts__task_assignments",
            filter=active & Q(project_contracts__task_assignments__status="in_progress"),
            distinct=True,
        ),
    ).order_by("active_projects", "active_tasks", "full_name")
    return Response(rows.values("id", "full_name", "active_projects", "active_tasks"))


@api_view(["GET"])
@permission_classes([IsAdminOrDepartmentManager])
def department_stats(request):
    """3. По отделам: сотрудники, средний оклад и число проектов."""
    departments = Department.objects.all()
    if not is_admin(request.user):
        departments = departments.filter(manager=request.user)
    working = Q(employees__end_date__isnull=True)
    # средний оклад считается подзапросом, чтобы JOIN с договорами не исказил среднее
    salary = (
        Employee.objects.filter(department=OuterRef("pk"), end_date__isnull=True)
        .values("department")
        .annotate(value=Round(Avg("position__salary"), 2))
        .values("value")
    )
    rows = departments.annotate(
        employees_count=Count("employees", filter=working, distinct=True),
        avg_salary=Subquery(salary),
        projects_count=Count(
            "employees__project_contracts__project",
            filter=Q(employees__project_contracts__status__in=OFFICIAL),
            distinct=True,
        ),
    ).order_by("name")
    return Response(rows.values("id", "name", "employees_count", "avg_salary", "projects_count"))


@api_view(["GET"])
def customer_stats(request):
    """4. По заказчикам: всего проектов, выполненных, в работе и просроченных."""
    customers = Customer.objects.all()
    if not is_admin(request.user):
        customers = customers.filter(user=request.user)
    overdue = Q(
        projects__actual_end_date__isnull=True,
        projects__expected_end_date__lt=timezone.localdate(),
        projects__status__in=("in_progress", "suspended", "accepted"),
    )
    rows = customers.annotate(
        total=Count("projects"),
        completed=Count("projects", filter=Q(projects__status="completed")),
        in_progress=Count("projects", filter=Q(projects__status="in_progress")),
        overdue=Count("projects", filter=overdue),
    ).order_by("-total", "pk")
    return Response(
        rows.values("id", "contact_name", "total", "completed", "in_progress", "overdue")
    )


urlpatterns = [
    path("projects/", project_progress),
    path("employees/", employee_workload),
    path("departments/", department_stats),
    path("customers/", customer_stats),
]