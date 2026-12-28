from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import Department

OFFICIAL = ("in_progress", "completed", "suspended")

def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def manages_department(user):
    return Department.objects.filter(manager=user).exists()


class ReadOnlyOrAdminPermission(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (request.method in SAFE_METHODS or is_admin(request.user))
        )


class TaskAssignmentPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if is_admin(request.user) or request.method in SAFE_METHODS:
            return True
        return request.method == "PATCH"

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True

        if request.method in SAFE_METHODS:
            return (
                obj.contract.employee.user_id == request.user.pk
                or obj.contract.employee.department.manager_id == request.user.pk
            )

        return (
            request.method == "PATCH"
            and obj.contract.employee.user_id == request.user.pk
            and obj.status in OFFICIAL
            and obj.contract.status in OFFICIAL
        )


class IsAdminOrDepartmentManager(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            is_admin(request.user) or manages_department(request.user)
        )
