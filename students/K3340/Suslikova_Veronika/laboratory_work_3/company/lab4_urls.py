
"""Эндпоинты для интерфейса из лабораторной 4: профиль, активация, учётные записи."""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.urls import path
from rest_framework.authtoken.models import Token
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from .models import Customer, Department, Employee
from .permissions import is_admin
from .serializers import CustomerSerializer, DepartmentSerializer, EmployeeSerializer

User = get_user_model()


def error(text):
    return Response({"detail": text}, status=400)


def new_code(user):
    """Сбрасывает пароль и выдаёт одноразовый код (действует 3 дня)."""
    user.set_unusable_password()
    user.save(update_fields=["password"])
    Token.objects.filter(user=user).delete()
    return {"username": user.username, "code": default_token_generator.make_token(user)}


@api_view(["GET"])
def me(request):
    user = request.user
    department = getattr(user, "managed_department", None)
    customer = getattr(user, "customer_profile", None)
    employees = user.employee_records.select_related("department", "position")
    return Response({
        "username": user.username,
        "is_admin": is_admin(user),
        "managed_department": DepartmentSerializer(department).data if department else None,
        "customer": CustomerSerializer(customer).data if customer else None,
        "employees": EmployeeSerializer(employees, many=True).data,
    })


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def activate(request):
    """Первый вход: логин + код от администратора + новый пароль."""
    username = str(request.data.get("username", "")).strip()
    code = str(request.data.get("code", "")).strip()
    password = str(request.data.get("password", ""))
    user = User.objects.filter(username=username, is_active=True).first()
    if (
        not user
        or user.has_usable_password()
        or not default_token_generator.check_token(user, code)
    ):
        return error("Неверный логин или код активации.")
    try:
        validate_password(password, user)
    except ValidationError as exc:
        return Response({"password": exc.messages}, status=400)
    user.set_password(password)
    user.save(update_fields=["password"])
    return Response(status=204)


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def accounts(request):
    if request.method == "GET":
        users = User.objects.filter(is_staff=False, is_superuser=False).order_by("username")
        return Response([
            {"id": u.pk, "username": u.username, "active": u.has_usable_password()}
            for u in users
        ])

    kind = request.data.get("kind")
    number = str(request.data.get("number", "")).strip()
    username = str(request.data.get("username", "")).strip()
    targets = {
        "emp": (Employee, "user"),
        "cust": (Customer, "user"),
        "manager": (Department, "manager"),
    }
    if kind not in targets or not number.isdecimal():
        return error("Укажите, кого добавить, и числовой номер.")
    model, field = targets[kind]

    with transaction.atomic():
        record = model.objects.select_for_update().filter(pk=number).first()
        if not record:
            return error("Запись с таким номером не найдена.")
        if kind != "manager" and getattr(record, field):
            return error("У этой записи уже есть учётная запись.")

        if username:
            user = User.objects.filter(
                username=username, is_staff=False, is_superuser=False
            ).first()
            if not user:
                return error("Пользователь с таким логином не найден.")
        elif kind == "manager":
            return error("Для руководителя укажите существующий логин.")
        else:
            login = f"{kind}{record.pk}"
            if User.objects.filter(username=login).exists():
                return error(f"Логин {login} уже занят, укажите его в поле логина.")
            user = User.objects.create_user(username=login)

        # один пользователь может быть заказчиком или руководителем только один раз
        if kind != "emp" and model.objects.filter(**{field: user}).exclude(pk=record.pk).exists():
            return error("Этот логин уже привязан к другой такой записи.")
        # update() не запускает проверки дат, которые не пройдут у давно принятых сотрудников
        model.objects.filter(pk=record.pk).update(**{field: user})

        data = {"username": user.username} if username else new_code(user)
    return Response(data, status=201)


def ordinary_user(pk):
    return get_object_or_404(User, pk=pk, is_staff=False, is_superuser=False)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def reset(request, pk):
    return Response(new_code(ordinary_user(pk)))


@api_view(["DELETE"])
@permission_classes([IsAdminUser])
def delete_account(request, pk):
    ordinary_user(pk).delete()
    return Response(status=204)


urlpatterns = [
    path("me/", me),
    path("activate/", activate),
    path("accounts/", accounts),
    path("accounts/<int:pk>/", delete_account),
    path("accounts/<int:pk>/reset/", reset),
]
