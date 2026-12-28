from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator as tokens
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from rest_framework import viewsets
from rest_framework.decorators import action, api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from . import serializers as s
from .models import Customer, Department, Employee
from .permissions import is_admin

User = get_user_model()
@api_view(['GET'])
def me(request):
    u = request.user
    dep = Department.objects.filter(manager=u).first()
    cust = Customer.objects.filter(user=u).first()
    return Response({
        'username': u.username, 'is_admin': bool(is_admin(u)),
        'managed_department': s.DepartmentSerializer(dep).data if dep else None,
        'customer': s.CustomerSerializer(cust).data if cust else None,
        'employees': s.EmployeeSerializer(Employee.objects.filter(user=u), many=True).data})


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def activate(request):
    d = request.data
    u = User.objects.filter(username=d.get('username')).first()
    if not u or u.has_usable_password() or not tokens.check_token(u, d.get('code', '')):
        return Response({'detail': 'Неверный логин или код активации.'}, status=400)
    try:
        validate_password(d.get('password', ''), u)
    except ValidationError as e:
        return Response({'detail': ' '.join(e.messages)}, status=400)
    u.set_password(d['password'])
    u.save()
    return Response(status=204)


class AccountViewSet(viewsets.ViewSet):
    """Администратор создаёт и удаляет учётные записи; логин = emp<номер> или cust<номер>."""
    permission_classes = [IsAdminUser]

    def list(self, request):
        return Response([{'id': u.pk, 'username': u.username, 'active': u.has_usable_password(),
                          'is_admin': u.is_staff} for u in User.objects.order_by('username')])

    @transaction.atomic
    def create(self, request):
        kind, number = request.data.get('kind'), str(request.data.get('number', ''))
        model = {'emp': Employee, 'cust': Customer, 'manager': Department}.get(kind)
        obj = model and number.isdigit() and model.objects.filter(pk=number).first()
        if not obj:
            return Response({'detail': 'Запись с таким номером не найдена.'}, status=400)
        login = request.data.get('username') or f'{kind}{number}'
        u = User.objects.filter(username=login).first()
        new = u is None
        if new:
            if kind == 'manager':
                return Response({'detail': 'Укажите логин существующего сотрудника.'}, status=400)
            u = User(username=login)
            u.set_unusable_password()
            u.save()
        field = 'manager' if kind == 'manager' else 'user'
        try:
            with transaction.atomic():
                setattr(obj, field, u)
                obj.save(update_fields=[field])
        except IntegrityError:
            transaction.set_rollback(True)
            return Response({'detail': 'Эта учётная запись уже привязана к другой записи.'}, status=400)
        return Response({'username': login, 'code': tokens.make_token(u) if new else None}, status=201)

    @action(detail=True, methods=['post'])
    def reset(self, request, pk=None):
        u = User.objects.filter(pk=pk).exclude(pk=request.user.pk).first()
        if not u:
            return Response({'detail': 'Нельзя сбросить эту запись.'}, status=400)
        u.set_unusable_password()
        u.save()
        return Response({'username': u.username, 'code': tokens.make_token(u)})

    def destroy(self, request, pk=None):
        User.objects.filter(pk=pk).exclude(pk=request.user.pk).delete()
        return Response(status=204)
