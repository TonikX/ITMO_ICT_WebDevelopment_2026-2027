from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .permissions import OFFICIAL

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


class ModelValidationSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        instance = self.instance or self.Meta.model()
        for field, value in attrs.items():
            setattr(instance, field, value)
        try:
            instance.full_clean()
        except DjangoValidationError as exc:
            if hasattr(exc, "message_dict"):
                raise serializers.ValidationError(exc.message_dict) from exc
            raise serializers.ValidationError(exc.messages) from exc
        return attrs


class CustomerSerializer(ModelValidationSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Customer
        fields = "__all__"


class DepartmentSerializer(ModelValidationSerializer):
    manager = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Department
        fields = "__all__"


class PositionSerializer(ModelValidationSerializer):
    class Meta:
        model = Position
        fields = "__all__"


class EmployeeSerializer(ModelValidationSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    department_info = DepartmentSerializer(source="department", read_only=True)
    position_info = PositionSerializer(source="position", read_only=True)

    class Meta:
        model = Employee
        fields = "__all__"


class ProjectSerializer(ModelValidationSerializer):
    customer_info = CustomerSerializer(source="customer", read_only=True)

    class Meta:
        model = Project
        fields = "__all__"


class TaskSerializer(ModelValidationSerializer):
    project_info = ProjectSerializer(source="project", read_only=True)

    class Meta:
        model = Task
        fields = "__all__"


class ProjectContractSerializer(ModelValidationSerializer):
    project_info = ProjectSerializer(source="project", read_only=True)
    employee_info = EmployeeSerializer(source="employee", read_only=True)

    class Meta:
        model = ProjectContract
        fields = "__all__"


class TaskAssignmentSerializer(ModelValidationSerializer):
    task_info = TaskSerializer(source="task", read_only=True)
    contract_info = ProjectContractSerializer(source="contract", read_only=True)

    class Meta:
        model = TaskAssignment
        fields = "__all__"


class TaskAssignmentStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskAssignment
        fields = ("status",)

    def validate_status(self, value):
        if value not in OFFICIAL:
            raise serializers.ValidationError("Доступны: в работе, выполнен, приостановлен.")
        return value


class TaskWithStatusSerializer(TaskSerializer):
    status = serializers.SerializerMethodField()

    def get_status(self, task):
        return getattr(task, "status", "accepted")


class ProposalSerializer(serializers.Serializer):
    employee = serializers.PrimaryKeyRelatedField(
        queryset=Employee.objects.filter(end_date__isnull=True)
    )
    role_title = serializers.CharField(max_length=80, default="Исполнитель")
    duties = serializers.CharField(max_length=500, default="Согласуются с сотрудником")


class TeamMemberSerializer(serializers.ModelSerializer):
    employee_id = serializers.IntegerField(source="employee.pk")
    full_name = serializers.CharField(source="employee.full_name")
    position = serializers.CharField(source="employee.position.title")
    department = serializers.CharField(source="employee.department.name")

    class Meta:
        model = ProjectContract
        fields = ("employee_id", "full_name", "position", "department", "role_title")
