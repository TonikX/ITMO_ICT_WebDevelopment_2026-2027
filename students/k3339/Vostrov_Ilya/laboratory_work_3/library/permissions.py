from rest_framework.permissions import BasePermission, SAFE_METHODS


class EmployeeOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_staff or request.user.is_superuser


class CatalogAccess(EmployeeOnly):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or super().has_permission(request, view)
