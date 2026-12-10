"""Представления CRUD и транзакционные операции аэропорта"""

from functools import wraps

from django.db import IntegrityError, transaction
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from . import models
from .serializers import (
    FlightDetailSerializer,
    RouteDetailSerializer,
    SeatAssignmentSerializer,
    TicketSerializer,
)


def atomic_write(method):
    """Выполняет операцию записи в транзакции и преобразует ошибки целостности в ошибки API

    :param method: Метод записи представления
    :type method: Callable
    :return: Метод с атомарным выполнением
    :rtype: Callable
    """

    @wraps(method)
    def wrapped(*args, **kwargs):
        """Вызывает исходный метод в транзакции

        :param args: Позиционные аргументы исходного метода
        :type args: tuple
        :param kwargs: Именованные аргументы исходного метода
        :type kwargs: dict
        :raises ValidationError: Запись нарушает ограничения базы данных
        :return: Результат исходного метода
        :rtype: Any
        """
        try:
            with transaction.atomic():
                return method(*args, **kwargs)
        except IntegrityError as error:
            raise serializers.ValidationError(
                "Изменение нарушает уникальность или целостность связанных записей."
            ) from error

    return wrapped


class AirportViewSet(viewsets.ModelViewSet):
    """Реализует базовые операции над ресурсами с простыми и составными ключами"""

    key_fields = ()

    def get_queryset(self):
        """Упорядочивает выборку ресурса по первичному ключу

        :return: Упорядоченная выборка
        :rtype: QuerySet
        """
        return super().get_queryset().order_by("pk")

    def get_object(self):
        """Ищет объект по ключу из URL и проверяет объектные разрешения

        :raises Http404: Объект не найден
        :return: Объект текущего ресурса
        :rtype: Model
        """
        if not self.key_fields:
            return super().get_object()
        queryset = self.filter_queryset(self.get_queryset())
        filters = {field: self.kwargs[field] for field in self.key_fields}
        obj = get_object_or_404(queryset, **filters)
        self.check_object_permissions(self.request, obj)
        return obj

    @atomic_write
    def create(self, request, *args, **kwargs):
        """Создаёт объект ресурса в транзакции

        :param request: Входящий HTTP-запрос
        :type request: Request
        :param args: Позиционные аргументы маршрута
        :type args: tuple
        :param kwargs: Именованные аргументы маршрута
        :type kwargs: dict
        :return: Ответ о создании объекта
        :rtype: Response
        """
        return super().create(request, *args, **kwargs)

    @atomic_write
    def update(self, request, *args, **kwargs):
        """Обновляет объект ресурса в транзакции

        :param request: Входящий HTTP-запрос
        :type request: Request
        :param args: Позиционные аргументы маршрута
        :type args: tuple
        :param kwargs: Именованные аргументы маршрута
        :type kwargs: dict
        :return: Ответ с обновлённым объектом
        :rtype: Response
        """
        return super().update(request, *args, **kwargs)

    @atomic_write
    def destroy(self, request, *args, **kwargs):
        """Удаляет объект ресурса в транзакции

        :param request: Входящий HTTP-запрос
        :type request: Request
        :param args: Позиционные аргументы маршрута
        :type args: tuple
        :param kwargs: Именованные аргументы маршрута
        :type kwargs: dict
        :return: Ответ об удалении объекта
        :rtype: Response
        """
        return super().destroy(request, *args, **kwargs)


class RouteViewSet(AirportViewSet):
    """Предоставляет маршруты и список допустимых моделей в карточке маршрута"""

    def get_queryset(self):
        """Предзагружает допустимые модели при запросе карточки маршрута

        :return: Выборка маршрутов
        :rtype: QuerySet
        """
        queryset = super().get_queryset()
        if self.action == "retrieve":
            queryset = queryset.prefetch_related("allowed_models")
        return queryset

    def get_serializer_class(self):
        """Выбирает подробный сериализатор для карточки маршрута

        :return: Класс сериализатора маршрута
        :rtype: type[Serializer]
        """
        if self.action == "retrieve":
            return RouteDetailSerializer
        return super().get_serializer_class()


class FlightViewSet(AirportViewSet):
    """Предоставляет рейсы и подробные сведения об остановках и местах"""

    def get_queryset(self):
        """Предзагружает упорядоченные остановки и места для карточки рейса

        :return: Выборка рейсов
        :rtype: QuerySet
        """
        queryset = super().get_queryset()
        if self.action == "retrieve":
            queryset = queryset.prefetch_related(
                Prefetch(
                    "stops", queryset=models.FlightStop.objects.order_by("stop_number")
                ),
                Prefetch(
                    "seats", queryset=models.FlightSeat.objects.order_by("row", "label")
                ),
            )
        return queryset

    def get_serializer_class(self):
        """Выбирает подробный сериализатор для карточки рейса

        :return: Класс сериализатора рейса
        :rtype: type[Serializer]
        """
        if self.action == "retrieve":
            return FlightDetailSerializer
        return super().get_serializer_class()


def active_employments(queryset, on):
    """Оставляет трудоустройства, действующие на заданную дату

    Дата приёма входит в период, дата увольнения исключается

    :param queryset: Исходная выборка трудоустройств
    :type queryset: QuerySet[Employment]
    :param on: Дата проверки
    :type on: date
    :return: Выборка действующих трудоустройств
    :rtype: QuerySet[Employment]
    """
    return queryset.filter(hired_on__lte=on).filter(
        Q(dismissed_on__isnull=True) | Q(dismissed_on__gt=on)
    )


def sync_employer(employee):
    """Синхронизирует компанию сотрудника с последним действующим трудоустройством

    При совпадении дат приёма выбирает компанию с меньшим идентификатором

    :param employee: Сотрудник для обновления
    :type employee: Employee
    """
    company_id = (
        active_employments(
            models.Employment.objects.filter(employee=employee), timezone.localdate()
        )
        .order_by("-hired_on", "company_id")
        .values_list("company_id", flat=True)
        .first()
    )
    if employee.company_id != company_id:
        employee.company_id = company_id
        employee.save(update_fields=["company"])


class EmploymentViewSet(AirportViewSet):
    """Синхронизирует текущего работодателя при изменении трудоустройства"""

    def perform_create(self, serializer):
        """Блокирует запись сотрудника, сохраняет трудоустройство и обновляет работодателя

        :param serializer: Сериализатор с проверенными данными
        :type serializer: Serializer
        """
        employee = models.Employee.objects.select_for_update().get(
            pk=serializer.validated_data["employee"].pk
        )
        serializer.save()
        sync_employer(employee)

    def perform_update(self, serializer):
        """Блокирует запись сотрудника и обновляет работодателя после сохранения изменений

        :param serializer: Сериализатор с проверенными данными
        :type serializer: Serializer
        """
        employee = models.Employee.objects.select_for_update().get(
            pk=serializer.instance.employee_id
        )
        serializer.save()
        sync_employer(employee)

    def perform_destroy(self, instance):
        """Удаляет трудоустройство под блокировкой сотрудника и пересчитывает работодателя

        :param instance: Удаляемое трудоустройство
        :type instance: Employment
        """
        employee = models.Employee.objects.select_for_update().get(
            pk=instance.employee_id
        )
        instance.delete()
        sync_employer(employee)


class FlightSeatViewSet(AirportViewSet):
    """Управляет местами рейса и защищает места, закреплённые за билетами"""

    def get_queryset(self):
        """Блокирует изменяемые или удаляемые места до завершения транзакции

        :return: Выборка мест рейса
        :rtype: QuerySet
        """
        queryset = super().get_queryset()
        if self.action in {"update", "partial_update", "destroy"}:
            queryset = queryset.select_for_update()
        return queryset

    def perform_update(self, serializer):
        """Сохраняет изменения места при допустимом статусе

        :param serializer: Сериализатор с проверенными данными
        :type serializer: Serializer
        :raises ValidationError: Запрошена смена статуса места, закреплённого за билетом
        """
        seat = serializer.instance
        if models.Ticket.objects.filter(seat=seat).exists() and (
            serializer.validated_data.get("status", seat.status) != "occupied"
        ):
            raise serializers.ValidationError(
                {"status": "Место закреплено за билетом."}
            )
        serializer.save()


def reserve_seat(seat_id, flight_id):
    """Блокирует строку места и помечает доступное место занятым

    Вызывается внутри транзакции

    :param seat_id: Идентификатор места
    :type seat_id: int
    :param flight_id: Номер рейса
    :type flight_id: str
    :raises Http404: Место не найдено
    :raises ValidationError: Место занято, недоступно или относится к другому рейсу
    :return: Зарезервированное место
    :rtype: FlightSeat
    """
    seat = get_object_or_404(models.FlightSeat.objects.select_for_update(), pk=seat_id)
    if seat.flight_id != flight_id:
        raise serializers.ValidationError({"seat": "Место относится к другому рейсу."})
    if seat.status != "available" or models.Ticket.objects.filter(seat=seat).exists():
        raise serializers.ValidationError({"seat": "Место недоступно."})
    seat.status = "occupied"
    seat.save(update_fields=["status"])
    return seat


def release_seat(seat_id):
    """Возвращает месту статус доступного

    :param seat_id: Идентификатор места или ``None``, если места не было
    :type seat_id: int or None
    """
    if seat_id is not None:
        models.FlightSeat.objects.filter(pk=seat_id).update(status="available")


class TicketViewSet(AirportViewSet):
    """Управляет билетами и согласует их изменения с состоянием мест"""

    def get_queryset(self):
        """Блокирует билет при обновлении, удалении, назначении места или отмене

        :return: Выборка билетов
        :rtype: QuerySet
        """
        queryset = super().get_queryset()
        if self.action in {
            "update",
            "partial_update",
            "destroy",
            "assign_seat",
            "cancel",
        }:
            queryset = queryset.select_for_update()
        return queryset

    def perform_create(self, serializer):
        """Резервирует выбранное место перед сохранением нового билета

        :param serializer: Сериализатор с проверенными данными
        :type serializer: Serializer
        :raises ValidationError: Выбранное место недоступно или принадлежит другому рейсу
        """
        seat = serializer.validated_data.get("seat")
        if seat:
            seat = reserve_seat(seat.pk, serializer.validated_data["flight"].pk)
        serializer.save(seat=seat)

    def perform_destroy(self, instance):
        """Удаляет билет и освобождает закреплённое за ним место

        :param instance: Удаляемый билет
        :type instance: Ticket
        """
        seat_id = instance.seat_id
        instance.delete()
        release_seat(seat_id)

    @extend_schema(request=SeatAssignmentSerializer, responses=TicketSerializer)
    @action(detail=True, methods=["post"], url_path="assign-seat")
    @atomic_write
    def assign_seat(self, request, pk=None):
        """Назначает билету доступное место и освобождает прежнее

        Повторное назначение того же места возвращает билет без повторного резервирования

        :param request: Входящий HTTP-запрос
        :type request: Request
        :param pk: Идентификатор билета из URL
        :type pk: int or None
        :raises ValidationError: Билет отменён, тело запроса некорректно или место нельзя зарезервировать
        :return: Билет с назначенным местом
        :rtype: Response
        """
        ticket = self.get_object()
        if ticket.cancelled_at:
            raise serializers.ValidationError("Билет отменён.")
        payload = SeatAssignmentSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        seat_id = payload.validated_data["seat"].pk
        if ticket.seat_id == seat_id:
            return Response(self.get_serializer(ticket).data)
        old_seat_id = ticket.seat_id
        if old_seat_id:
            # Competing seat swaps must acquire row locks in the same order.
            list(
                models.FlightSeat.objects.select_for_update()
                .filter(pk__in=[old_seat_id, seat_id])
                .order_by("pk")
            )
        ticket.seat = reserve_seat(seat_id, ticket.flight_id)
        ticket.save(update_fields=["seat"])
        release_seat(old_seat_id)
        return Response(self.get_serializer(ticket).data)

    @extend_schema(request=None, responses=TicketSerializer)
    @action(detail=True, methods=["post"])
    @atomic_write
    def cancel(self, request, pk=None):
        """Отмечает билет отменённым и освобождает его место

        Повторный вызов возвращает уже отменённый билет

        :param request: Входящий HTTP-запрос
        :type request: Request
        :param pk: Идентификатор билета из URL
        :type pk: int or None
        :return: Билет со временем отмены и без назначенного места
        :rtype: Response
        """
        ticket = self.get_object()
        if ticket.cancelled_at is None:
            seat_id = ticket.seat_id
            ticket.cancelled_at = timezone.now()
            ticket.seat = None
            ticket.save(update_fields=["cancelled_at", "seat"])
            release_seat(seat_id)
        return Response(self.get_serializer(ticket).data)
