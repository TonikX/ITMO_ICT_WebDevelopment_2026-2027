from rest_framework.permissions import BasePermission


class IsZooStaffOrAdmin(BasePermission):
    """Cho phép tài khoản thuộc nhóm Staff/Admin hoặc superuser truy cập API Zoo."""

    message = 'Требуются права Staff или Admin.'

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return user.groups.filter(name__in=('Staff', 'Admin')).exists()


class IsZooAdmin(BasePermission):
    """Chỉ Admin hoặc superuser được thực hiện thao tác quản trị."""

    message = 'Требуются права Admin.'

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return user.is_superuser or user.groups.filter(name='Admin').exists()
