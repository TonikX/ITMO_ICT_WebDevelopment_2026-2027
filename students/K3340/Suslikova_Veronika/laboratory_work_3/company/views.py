from django.db import transaction
from django.db.models import Case, Exists, OuterRef, Q, Value, When
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import (
    Customer,
    Department,
    Employee,
    Position,
    Project,
    ProjectContract,
    Task,
    TaskAssignment,
)
from .permissions import (
    OFFICIAL,
    IsAdminOrDepartmentManager,
    ReadOnlyOrAdminPermission,
    TaskAssignmentPermission,
    is_admin,
    manages_department,
)
from .serializers import (
    CustomerSerializer,
    DepartmentSerializer,
    EmployeeSerializer,
    PositionSerializer,
    ProjectContractSerializer,
    ProjectSerializer,
    ProposalSerializer,
    TaskAssignmentSerializer,
    TaskAssignmentStatusSerializer,
    TaskSerializer,
    TaskWithStatusSerializer,
    TeamMemberSerializer,
)


def propose(request, project, task=None):
    """Руководитель предлагает своего сотрудника: создаются записи со статусом «Принят»."""
    serializer = ProposalSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = dict(serializer.validated_data)
    employee = data.pop("employee")
    if not is_admin(request.user) and employee.department.manager_id != request.user.pk:
        return Response({"detail": "Это сотрудник другого отдела."}, status=403)
    with transaction.atomic():
        contract, created = ProjectContract.objects.get_or_create(
            project=project, employee=employee, defaults={**data, "status": "accepted"}
        )
        if task and contract.status != "rejected":
            _, created = TaskAssignment.objects.get_or_create(
                task=task, contract=contract, defaults={"status": "accepted"}
            )
    if not created:
        return Response({"detail": "Сотрудник уже предложен, назначен или отклонен."}, status=400)
    return Response({"contract": contract.pk, "status": "accepted"}, status=201)


def team(contracts):
    contracts = contracts.filter(status__in=OFFICIAL).select_related(
        "employee__position", "employee__department"
    )
    return Response(TeamMemberSerializer(contracts, many=True).data)


class CustomerViewSet(ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Customer.objects.all()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(user=self.request.user)


class DepartmentViewSet(ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Department.objects.all()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(manager=self.request.user)


class PositionViewSet(ModelViewSet):
    queryset = Position.objects.all()
    serializer_class = PositionSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Position.objects.all()
        if is_admin(self.request.user):
            return queryset
        return queryset.none()


class EmployeeViewSet(ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    filter_params = {
        "id": "id",
        "department": "department_id",
        "project": "project_contracts__project_id",
    }
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Employee.objects.select_related("department", "position", "user")
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(
            Q(user=self.request.user) | Q(department__manager=self.request.user)
        ).distinct()


class ProjectViewSet(ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    filter_params = {
        "id": "id",
        "status": "status",
        "start_from": "start_date__gte",
        "start_to": "start_date__lte",
    }
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = Project.objects.select_related("customer")
        user = self.request.user
        if is_admin(user) or manages_department(user):
            return queryset
        return queryset.filter(
            Q(customer__user=user)
            | Q(contracts__employee__user=user, contracts__status__in=OFFICIAL)
        ).distinct()

    @action(detail=True)
    def team(self, request, pk=None):
        return team(self.get_object().contracts.all())

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrDepartmentManager])
    def propose(self, request, pk=None):
        return propose(request, self.get_object())


class TaskViewSet(ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskWithStatusSerializer
    filter_params = {
        "id": "id",
        "status": "status",
        "start_from": "start_date__gte",
        "start_to": "start_date__lte",
    }
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        def has(value):
            return Exists(TaskAssignment.objects.filter(task=OuterRef("pk"), status=value))

        # у задания нет поля статуса — вычисляем его по назначениям исполнителей
        queryset = Task.objects.select_related("project", "project__customer").annotate(
            status=Case(
                When(actual_end_date__isnull=False, then=Value("completed")),
                When(has("in_progress"), then=Value("in_progress")),
                When(has("suspended"), then=Value("suspended")),
                When(has("completed"), then=Value("completed")),
                default=Value("accepted"),
            )
        )
        user = self.request.user
        if is_admin(user) or manages_department(user):
            return queryset
        return queryset.filter(
            Q(project__customer__user=user)
            | Q(
                assignments__contract__employee__user=user,
                assignments__contract__status__in=OFFICIAL,
                assignments__status__in=OFFICIAL,
            )
        ).distinct()

    @action(detail=True)
    def team(self, request, pk=None):
        ids = self.get_object().assignments.filter(status__in=OFFICIAL).values("contract_id")
        return team(ProjectContract.objects.filter(pk__in=ids))

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrDepartmentManager])
    def propose(self, request, pk=None):
        task = self.get_object()
        return propose(request, task.project, task)


class ProjectContractViewSet(ModelViewSet):
    queryset = ProjectContract.objects.all()
    serializer_class = ProjectContractSerializer
    permission_classes = (ReadOnlyOrAdminPermission,)

    def get_queryset(self):
        queryset = ProjectContract.objects.select_related(
            "project",
            "project__customer",
            "employee",
            "employee__department",
            "employee__position",
            "employee__user",
        )
        user = self.request.user
        if is_admin(user):
            return queryset
        return queryset.filter(
            Q(employee__user=user, status__in=OFFICIAL)
            | Q(employee__department__manager=user)
        ).distinct()


class TaskAssignmentViewSet(ModelViewSet):
    queryset = TaskAssignment.objects.all()
    permission_classes = (TaskAssignmentPermission,)

    def get_queryset(self):
        queryset = TaskAssignment.objects.select_related(
            "task",
            "task__project",
            "contract",
            "contract__project",
            "contract__employee",
            "contract__employee__department",
            "contract__employee__position",
            "contract__employee__user",
        )
        user = self.request.user
        if is_admin(user):
            return queryset
        return queryset.filter(
            Q(
                contract__employee__user=user,
                status__in=OFFICIAL,
                contract__status__in=OFFICIAL,
            )
            | Q(contract__employee__department__manager=user)
        ).distinct()

    def get_serializer_class(self):
        if is_admin(self.request.user):
            return TaskAssignmentSerializer
        if self.request.method == "PATCH":
            return TaskAssignmentStatusSerializer
        return TaskAssignmentSerializer

    def partial_update(self, request, *args, **kwargs):
        if not is_admin(request.user) and set(request.data) != {"status"}:
            return Response(
                {"detail": "Сотрудник может изменить только поле status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().partial_update(request, *args, **kwargs)