from rest_framework.permissions import BasePermission


OPERATORS_GROUP_NAME = "Операторы"


def is_operator(user):
    return user.is_authenticated and user.groups.filter(name=OPERATORS_GROUP_NAME).exists()


class IsOperator(BasePermission):
    def has_permission(self, request, view):
        return is_operator(request.user)
