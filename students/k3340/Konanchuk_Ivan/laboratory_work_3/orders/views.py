from django.db import transaction
from django.db.models import F, Prefetch, Sum
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from rest_framework.permissions import SAFE_METHODS, IsAuthenticated
from rest_framework.response import Response

from .models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem
from .permissions import IsOperator, is_operator
from .serializers import (
    ItemSerializer, JobSerializer, MaterialSerializer, OperatorOrderSerializer,
    OrderInputSerializer, OrderSerializer, PartModelSerializer, PrinterSerializer,
)


class Conflict(APIException):
    status_code = 409


class CatalogViewSet(viewsets.ModelViewSet):
    lookup_value_converter = "int"
    permission_classes = [IsOperator]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as error:
            raise Conflict(self.protected_message) from error


class MaterialViewSet(CatalogViewSet):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    protected_message = "Материал используется в позиции заказа."

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return super().get_permissions()


class PrinterViewSet(CatalogViewSet):
    queryset = Printer.objects.all()
    serializer_class = PrinterSerializer
    protected_message = "На принтере зарегистрированы запуски печати."


class PartModelViewSet(viewsets.ModelViewSet):
    lookup_value_converter = "int"
    serializer_class = PartModelSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = PartModel.objects.select_related("owner")
        if self.action == "list" and not is_operator(self.request.user):
            return queryset.filter(owner=self.request.user)
        return queryset

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.owner_id != request.user.pk and not is_operator(request.user):
            raise PermissionDenied("3D-модель принадлежит другому пользователю.")
        return Response(self.get_serializer(instance).data)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        instance = get_object_or_404(PartModel.objects.select_for_update().select_related("owner"), pk=kwargs["pk"])
        if instance.owner_id != request.user.pk:
            raise PermissionDenied("3D-модель принадлежит другому пользователю.")
        if instance.order_items.exists():
            raise Conflict("Нельзя изменить 3D-модель, которая используется в заказе.")
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get("partial", False))
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        instance = get_object_or_404(PartModel.objects.select_for_update(), pk=kwargs["pk"])
        if instance.owner_id != request.user.pk:
            raise PermissionDenied("3D-модель принадлежит другому пользователю.")
        try:
            instance.delete()
        except ProtectedError as error:
            raise Conflict("3D-модель используется в позиции заказа.") from error
        return Response(status=204)


def order_cards(include_jobs=False):
    items = PrintOrderItem.objects.select_related("material", "part_model").annotate(
        printed_qty=Sum("jobs__printed_qty", default=0)
    ).order_by("id")
    if include_jobs:
        items = items.prefetch_related(
            Prefetch("jobs", queryset=PrintJob.objects.select_related("printer", "item", "item__part_model"))
        )
    return PrintOrder.objects.select_related("client", "operator").prefetch_related(Prefetch("items", queryset=items))


def check_owner(order, user):
    if order.client_id != user.pk:
        raise PermissionDenied("Заказ принадлежит другому клиенту.")


def editable_order(pk, user):
    order = get_object_or_404(PrintOrder.objects.select_for_update(), pk=pk)
    check_owner(order, user)
    if order.status != PrintOrder.Status.NEW or PrintJob.objects.filter(item__order=order).exists():
        raise Conflict("Изменить или удалить можно только новый заказ без запусков.")
    return order


def active_order(pk, user):
    order = get_object_or_404(PrintOrder.objects.select_for_update(), pk=pk)
    if order.status != PrintOrder.Status.IN_PROGRESS:
        raise Conflict("Заказ должен быть в работе.")
    if order.operator_id != user.pk:
        raise PermissionDenied("Заказ взял другой оператор.")
    return order


def lock_and_check_part_models(items, user):
    model_ids = sorted({item["part_model"].pk for item in items})
    locked = list(PartModel.objects.select_for_update().filter(pk__in=model_ids).order_by("pk"))
    if len(locked) != len(model_ids):
        raise ValidationError({"items": "Выбранная 3D-модель не найдена."})
    if not is_operator(user) and any(part_model.owner_id != user.pk for part_model in locked):
        raise PermissionDenied("Можно указывать только свои 3D-модели.")


def save_items(order, items):
    PrintOrderItem.objects.bulk_create([PrintOrderItem(order=order, **item) for item in items])


class OrderViewSet(viewsets.ViewSet):
    lookup_value_converter = "int"

    def list(self, request):
        orders = order_cards()
        if not is_operator(request.user):
            orders = orders.filter(client=request.user)
        if "status" in request.query_params:
            status = request.query_params["status"]
            if status not in PrintOrder.Status.values:
                raise ValidationError({"status": "Неизвестный статус заказа."})
            orders = orders.filter(status=status)
        return Response(OrderSerializer(orders, many=True).data)

    def retrieve(self, request, pk):
        operator = is_operator(request.user)
        order = get_object_or_404(order_cards(include_jobs=operator), pk=pk)
        if not operator:
            check_owner(order, request.user)
        serializer = OperatorOrderSerializer if operator else OrderSerializer
        return Response(serializer(order).data)

    def card(self, order, status=200):
        return Response(OrderSerializer(order_cards().get(pk=order.pk)).data, status=status)

    @transaction.atomic
    def create(self, request):
        payload = OrderInputSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        items = payload.validated_data["items"]
        lock_and_check_part_models(items, request.user)
        order = PrintOrder.objects.create(client=request.user)
        save_items(order, items)
        return self.card(order, status=201)

    @transaction.atomic
    def update(self, request, pk):
        order = editable_order(pk, request.user)
        payload = OrderInputSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        items = payload.validated_data["items"]
        lock_and_check_part_models(items, request.user)
        order.items.all().delete()
        save_items(order, items)
        return self.card(order)

    partial_update = update

    @transaction.atomic
    def destroy(self, request, pk):
        editable_order(pk, request.user).delete()
        return Response(status=204)

    def visible_order(self, request, pk):
        order = get_object_or_404(PrintOrder, pk=pk)
        if order.client_id != request.user.pk and not is_operator(request.user):
            raise PermissionDenied("Заказ принадлежит другому клиенту.")
        return order

    @action(detail=True)
    def items(self, request, pk):
        order = self.visible_order(request, pk)
        items = order.items.select_related("part_model").order_by("id")
        return Response({"id": order.pk, "status": order.status, "items": ItemSerializer(items, many=True).data})

    @action(detail=True)
    def materials(self, request, pk):
        order = self.visible_order(request, pk)
        materials = order.materials.distinct().order_by("id")
        return Response({"id": order.pk, "status": order.status, "materials": MaterialSerializer(materials, many=True).data})

    @action(detail=True, methods=["post"], permission_classes=[IsOperator])
    @transaction.atomic
    def take(self, request, pk):
        order = get_object_or_404(PrintOrder.objects.select_for_update(), pk=pk)
        if order.status != PrintOrder.Status.NEW or order.operator_id is not None:
            raise Conflict("Заказ уже взят в работу.")
        order.status = PrintOrder.Status.IN_PROGRESS
        order.operator = request.user
        order.save(update_fields=["status", "operator"])
        return self.card(order)

    @action(detail=True, permission_classes=[IsOperator])
    def jobs(self, request, pk):
        order = get_object_or_404(PrintOrder, pk=pk)
        jobs = PrintJob.objects.filter(item__order=order).select_related("printer", "item", "item__part_model")
        return Response(JobSerializer(jobs, many=True).data)

    @jobs.mapping.post
    @transaction.atomic
    def record_job(self, request, pk):
        order = active_order(pk, request.user)
        payload = JobSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        item = payload.validated_data["item"]
        if item.order_id != order.pk:
            raise ValidationError({"item_id": "Позиция не принадлежит заказу."})
        part_model = item.part_model
        printer = payload.validated_data["printer"]
        if (
            part_model.width_mm > printer.width_mm
            or part_model.depth_mm > printer.depth_mm
            or part_model.height_mm > printer.height_mm
        ):
            raise ValidationError({"printer_id": "Габариты 3D-модели превышают рабочую область выбранного принтера."})
        if not order.created_at <= payload.validated_data["printed_at"] <= timezone.now():
            raise ValidationError({"printed_at": "Укажите время между созданием заказа и текущим моментом."})
        total = item.jobs.aggregate(total=Sum("printed_qty", default=0))["total"]
        if total + payload.validated_data["printed_qty"] > item.quantity:
            raise Conflict("Число годных экземпляров превышает заказанное количество.")
        payload.save()
        return Response(payload.data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsOperator])
    @transaction.atomic
    def complete(self, request, pk):
        order = active_order(pk, request.user)
        items = order.items.annotate(total=Sum("jobs__printed_qty", default=0))
        if not items.exists() or items.exclude(total=F("quantity")).exists():
            raise Conflict("Для завершения необходимо напечатать все позиции в заказанном количестве.")
        order.status = PrintOrder.Status.COMPLETED
        order.completed_at = timezone.now()
        order.save(update_fields=["status", "completed_at"])
        return self.card(order)
