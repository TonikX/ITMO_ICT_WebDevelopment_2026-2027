import re
from datetime import date, datetime, time

from django.db.models import Avg, Count, F, Q, Sum
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Material, PrintOrder
from .permissions import IsOperator


def period_bound(params, key):
    value = params.get(key, "")
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            bound = datetime.combine(date.fromisoformat(value), time.min)
        elif re.match(r"\d{4}-\d{2}-\d{2}[Tt ]\d{2}", value):
            bound = datetime.fromisoformat(value)
        else:
            raise ValueError
    except ValueError:
        raise ValidationError({key: "Укажите дату YYYY-MM-DD или дату и время в формате ISO-8601."})
    if timezone.is_naive(bound):
        bound = timezone.make_aware(bound, timezone.get_default_timezone())
    return bound


def report_view(build_report):
    @api_view(["GET"])
    @permission_classes([IsOperator])
    def view(request):
        start = period_bound(request.query_params, "start")
        end = period_bound(request.query_params, "end")
        if start >= end:
            raise ValidationError({"end": "Конец периода должен быть позже начала."})
        period = {"start": start.isoformat(), "end": end.isoformat()}
        return Response({"period": period, **build_report(start, end)})

    return view


@report_view
def orders_by_status(start, end):
    groups = PrintOrder.objects.filter(created_at__gte=start, created_at__lt=end).values("status").annotate(
        count=Count("pk")
    )
    counts = {row["status"]: row["count"] for row in groups}
    return {"statuses": [{"status": status, "count": counts.get(status, 0)} for status in PrintOrder.Status.values],
            "total": sum(counts.values())}


@report_view
def orders_by_material(start, end):
    created = Q(orders__created_at__gte=start, orders__created_at__lt=end)
    materials = Material.objects.annotate(orders_count=Count("orders", filter=created, distinct=True))
    return {"materials": list(materials.order_by("id").values("id", "name", "orders_count"))}


@report_view
def printed_items(start, end):
    completed = Q(order_items__order__status=PrintOrder.Status.COMPLETED,
                  order_items__order__completed_at__gte=start, order_items__order__completed_at__lt=end)
    materials = Material.objects.annotate(printed_qty=Sum("order_items__jobs__printed_qty", filter=completed, default=0))
    return {"materials": list(materials.order_by("id").values("id", "name", "printed_qty"))}


@report_view
def avg_completion_time(start, end):
    orders = PrintOrder.objects.filter(status=PrintOrder.Status.COMPLETED, completed_at__gte=start, completed_at__lt=end)
    stats = orders.aggregate(count=Count("pk"), duration=Avg(F("completed_at") - F("created_at")))
    duration = stats["duration"]
    return {"completed_orders_count": stats["count"],
            "avg_completion_hours": round(duration.total_seconds() / 3600, 4) if duration is not None else None}
