from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Count, F, Q, Sum
from django.utils import timezone

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Application, ApplicationItem, Employee, PaymentOrder
from .serializers import PeriodFilterSerializer


def completed_items(params):
    items = ApplicationItem.objects.filter(
        application__status=Application.Status.COMPLETED,
        application__payment_order__status=PaymentOrder.Status.PAID,
        application__payment_order__paid_on__isnull=False,
    )

    if "date_from" in params:
        items = items.filter(
            application__payment_order__paid_on__gte=params["date_from"]
        )
    if "date_to" in params:
        items = items.filter(application__payment_order__paid_on__lte=params["date_to"])

    return items


class ReportViewSet(viewsets.ViewSet):
    permission_classes = [IsAdminUser]

    @action(detail=False, methods=["get"], url_path="completed-works")
    def completed_works(self, request):
        filters = PeriodFilterSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)

        rows = (
            completed_items(filters.validated_data)
            .values(
                "id",
                "application_id",
                paid_on=F("application__payment_order__paid_on"),
                client_name=F("application__client__name"),
                service_code=F("service__code"),
                employee_last_name=F("employee__last_name"),
            )
            .order_by("-paid_on", "id")
        )

        return Response(list(rows))

    @action(detail=False, methods=["get"], url_path="employee-applications")
    def employee_applications(self, request):
        filters = PeriodFilterSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        items = completed_items(filters.validated_data)

        rows = (
            Employee.objects.annotate(
                application_count=Count(
                    "application_items__application",
                    filter=Q(application_items__in=items),
                    distinct=True,
                ),
            )
            .values(
                "id",
                "first_name",
                "last_name",
                "application_count",
            )
            .order_by("-application_count", "last_name", "id")
        )

        return Response(list(rows))

    @action(detail=False, methods=["get"], url_path="quarterly-work")
    def quarterly_work(self, request):
        today = timezone.localdate()
        quarter_start_month = ((today.month - 1) // 3) * 3 + 1
        current_quarter_start = today.replace(month=quarter_start_month, day=1)
        date_to = current_quarter_start - timedelta(days=1)
        date_from = date_to.replace(month=date_to.month - 2, day=1)

        rows = list(
            completed_items({"date_from": date_from, "date_to": date_to})
            .values(
                "employee_id",
                "employee__first_name",
                "employee__last_name",
                "service_id",
                "service__code",
                "service__name",
                "service__unit",
            )
            .annotate(
                quantity_total=Sum("quantity"),
                cost_total=Sum(F("quantity") * F("unit_price")),
            )
            .order_by("employee__last_name", "employee_id", "service__code")
        )

        for row in rows:
            cost = row["cost_total"].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            row["quantity_total"] = f"{row['quantity_total']:.2f}"
            row["cost_total"] = f"{cost:.2f}"

        return Response(
            {
                "date_from": date_from,
                "date_to": date_to,
                "rows": rows,
            }
        )
