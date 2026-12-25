"""Классы разрешений DRF для разделения доступа библиотекаря и читателя."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsLibrarian(BasePermission):
    """Доступ только для библиотекаря (роль librarian или staff/superuser)."""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_librarian)


class IsLibrarianOrReadOnly(BasePermission):
    """Чтение доступно любому авторизованному пользователю, изменение — только библиотекарю."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return user.is_librarian
