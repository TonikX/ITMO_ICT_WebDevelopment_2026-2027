from rest_framework.permissions import BasePermission, SAFE_METHODS


class StaffOnly(BasePermission):
    message = "Эта операция доступна только сотруднику с административными правами."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_staff or request.user.is_superuser)
        )


class ReadAuthenticatedWriteStaff(StaffOnly):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.method in SAFE_METHODS or super().has_permission(request, view))
        )
