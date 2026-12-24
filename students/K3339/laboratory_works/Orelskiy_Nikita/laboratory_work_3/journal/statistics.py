from django.db.models import Count, F, Q
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Climber, Mountain, Participation
from .serializers import AscentSerializer, MountainSerializer
from .views import journal


class Period(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()

    def validate(self, attrs):
        if attrs["start"] > attrs["end"]:
            raise serializers.ValidationError({"end": "Дата конца периода раньше начала."})
        return attrs


def in_period(request):
    period = Period(data=request.query_params)
    period.is_valid(raise_exception=True)
    start, end = period.validated_data["start"], period.validated_data["end"]
    if start > timezone.localdate():
        return journal().none()
    return (
        journal()
        .filter(actual_start__date__lte=end)
        .filter(Q(actual_end__date__gte=start) | Q(actual_end__isnull=True))
        .order_by("actual_start", "pk")
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def climbers(request):
    people = Climber.objects.filter(ascents__in=in_period(request))
    return Response(
        people.values("id", "full_name", club_name=F("club__name"))
        .distinct()
        .order_by("full_name", "id")
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def ascents(request):
    return Response(
        AscentSerializer(in_period(request), many=True, context={"request": request}).data
    )


@api_view(["GET"])
def mountains(request):
    rows = Mountain.objects.annotate(
        count=Count(
            "ascents__climbers", filter=Q(ascents__actual_start__isnull=False), distinct=True
        )
    )
    return Response(rows.order_by("name", "id").values("id", "name", "count"))


@api_view(["GET"])
def unused(request):
    items = Mountain.objects.exclude(ascents__actual_start__isnull=False).order_by(
        "name", "pk"
    )
    return Response(MountainSerializer(items, many=True).data)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def history(request):
    rows = (
        Participation.objects.filter(ascent__actual_start__isnull=False)
        .values(
            "climber",
            full_name=F("climber__full_name"),
            mountain=F("ascent__mountain_id"),
            mountain_name=F("ascent__mountain__name"),
        )
        .annotate(count=Count("pk"))
        .order_by("full_name", "climber", "mountain_name", "mountain")
    )
    return Response(rows)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def report(request):
    rows = (
        in_period(request)
        .values(
            "id",
            "mountain",
            "section",
            "actual_start",
            mountain_name=F("mountain__name"),
            section_name=F("section__name"),
        )
        .annotate(count=Count("participants"))
        .order_by("mountain_name", "mountain", "actual_start", "id")
    )
    return Response(
        {
            "start": request.query_params["start"],
            "end": request.query_params["end"],
            "rows": rows,
            "total": sum(row["count"] for row in rows),
        }
    )
