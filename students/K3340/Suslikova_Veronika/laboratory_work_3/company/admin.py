from django.contrib import admin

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


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "contact_name",
        "customer_type",
        "organization_name",
        "user",
        "phone",
    )
    list_filter = ("customer_type",)
    search_fields = ("contact_name", "organization_name", "email", "user__username")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "manager")
    search_fields = ("name", "manager__username")


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("title", "salary", "rate")
    search_fields = ("title",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "user",
        "department",
        "position",
        "employment_type",
    )
    list_filter = ("department", "employment_type")
    search_fields = ("full_name", "user__username")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "customer", "status", "start_date", "expected_end_date")
    list_filter = ("status", "customer")
    search_fields = ("name", "customer__contact_name", "customer__organization_name")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("name", "project", "start_date", "expected_end_date")
    list_filter = ("project",)
    search_fields = ("name", "project__name")


@admin.register(ProjectContract)
class ProjectContractAdmin(admin.ModelAdmin):
    list_display = ("role_title", "employee", "project", "status", "signed_date")
    list_filter = ("status", "project")
    search_fields = ("role_title", "employee__full_name", "project__name")


@admin.register(TaskAssignment)
class TaskAssignmentAdmin(admin.ModelAdmin):
    list_display = ("task", "contract", "status")
    list_filter = ("status",)
