from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from django.db.models.deletion import ProtectedError
from rest_framework import status

from . import services
from .models import (
    Application,
    ApplicationItem,
    Client,
    Employee,
    Material,
    Service,
    ServiceType,
    PaymentOrder,
)
from .serializers import (
    ApplicationItemSerializer,
    ApplicationSerializer,
    ClientSerializer,
    EmployeeSerializer,
    MaterialSerializer,
    ServiceSerializer,
    ServiceTypeSerializer,
    PaymentOrderFilterSerializer,
    PaymentOrderSerializer,
    ApplicationFilterSerializer,
    ServiceCatalogSerializer,
)


class ApplicationViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Application.objects.prefetch_related(
        Prefetch(
            "items",
            queryset=ApplicationItem.objects.select_related("service")
            .prefetch_related("materials")
            .order_by("id"),
        )
    ).order_by("-id")
    serializer_class = ApplicationSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "list":
            return queryset

        filters = ApplicationFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        params = filters.validated_data

        if "client" in params:
            queryset = queryset.filter(client_id=params["client"])
        if "status" in params:
            queryset = queryset.filter(status=params["status"])
        if "date_from" in params:
            queryset = queryset.filter(created_on__gte=params["date_from"])
        if "date_to" in params:
            queryset = queryset.filter(created_on__lte=params["date_to"])

        return queryset

    def _apply_transition(self, transition):
        application = self.get_object()

        try:
            transition(application.pk)
        except Application.DoesNotExist as error:
            raise NotFound("Заявка не найдена.") from error
        except DjangoValidationError as error:
            raise ValidationError({"detail": error.messages}) from error

        application.refresh_from_db()
        return Response(self.get_serializer(application).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self._apply_transition(services.approve_application)

    @action(detail=True, methods=["post"], url_path="issue-payment")
    def issue_payment(self, request, pk=None):
        return self._apply_transition(services.issue_payment_order)

    @action(detail=True, methods=["post"], url_path="confirm-payment")
    def confirm_payment(self, request, pk=None):
        return self._apply_transition(services.confirm_payment)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return self._apply_transition(services.cancel_application)

    def _get_new_application(self, pk):
        application = get_object_or_404(
            Application.objects.select_for_update(),
            pk=pk,
        )
        self.check_object_permissions(self.request, application)

        if application.status != Application.Status.NEW:
            raise ValidationError(
                {"detail": "Менять позиции можно только в новой заявке."}
            )

        return application

    @action(detail=True, methods=["post"], url_path="items")
    @transaction.atomic
    def add_item(self, request, pk=None):
        application = self._get_new_application(pk)

        serializer = ApplicationItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(application=application)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["patch", "delete"],
        url_path=r"items/(?P<item_id>[0-9]+)",
    )
    @transaction.atomic
    def change_item(self, request, pk=None, item_id=None):
        application = self._get_new_application(pk)
        item = get_object_or_404(application.items.all(), pk=item_id)

        if request.method == "DELETE":
            item.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = ApplicationItemSerializer(item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class DirectoryViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]

    def perform_destroy(self, instance):
        try:
            super().perform_destroy(instance)
        except ProtectedError as error:
            raise ValidationError(
                {"detail": "Эта запись уже используется в других данных агентства."}
            ) from error


class ClientViewSet(DirectoryViewSet):
    queryset = Client.objects.prefetch_related("applications").order_by("id")
    serializer_class = ClientSerializer


class EmployeeViewSet(DirectoryViewSet):
    queryset = Employee.objects.order_by("id")
    serializer_class = EmployeeSerializer


class ServiceTypeViewSet(DirectoryViewSet):
    queryset = ServiceType.objects.order_by("id")
    serializer_class = ServiceTypeSerializer

    @action(detail=False, methods=["get"])
    def catalog(self, request):
        service_types = self.get_queryset().prefetch_related(
            Prefetch("services", queryset=Service.objects.order_by("code")),
        )
        serializer = ServiceCatalogSerializer(service_types, many=True)
        return Response(serializer.data)


class ServiceViewSet(DirectoryViewSet):
    queryset = Service.objects.order_by("id")
    serializer_class = ServiceSerializer


class MaterialViewSet(DirectoryViewSet):
    queryset = Material.objects.order_by("id")
    serializer_class = MaterialSerializer


class PaymentOrderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        PaymentOrder.objects.select_related("application__client")
        .prefetch_related(
            Prefetch(
                "application__items",
                queryset=ApplicationItem.objects.select_related("service")
                .prefetch_related("materials")
                .order_by("id"),
            )
        )
        .order_by("-issued_on", "-id")
    )
    serializer_class = PaymentOrderSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "list":
            return queryset

        filters = PaymentOrderFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        params = filters.validated_data

        if "date_from" in params:
            queryset = queryset.filter(issued_on__gte=params["date_from"])
        if "date_to" in params:
            queryset = queryset.filter(issued_on__lte=params["date_to"])
        if "status" in params:
            queryset = queryset.filter(status=params["status"])

        return queryset
