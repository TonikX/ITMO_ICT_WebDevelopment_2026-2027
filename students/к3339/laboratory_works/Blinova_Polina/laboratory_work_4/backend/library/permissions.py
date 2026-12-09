from rest_framework.permissions import BasePermission


class IsLibrarian(BasePermission):

    message = (
        'Доступ разрешён только '
        'работникам библиотеки.'
    )

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if not user.is_active:
            return False

        if user.is_superuser:
            return True

        return user.groups.filter(
            name='Librarians'
        ).exists()
