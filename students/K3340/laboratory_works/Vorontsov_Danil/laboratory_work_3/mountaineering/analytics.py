from datetime import date, datetime, time, timedelta
from itertools import groupby

from django.db.models import Count, Exists, OuterRef, Q
from django.db.models.functions import Coalesce, Now
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Ascent, Climber, Mountain, Participation
from .serializers import AscentSerializer, ClimberSerializer, MountainSerializer, PeriodSerializer


def period_ascents(request):
    period = PeriodSerializer(data=request.query_params)
    period.is_valid(raise_exception=True)
    first = period.validated_data["date_from"]
    last = period.validated_data["date_to"]
    start_at = timezone.make_aware(datetime.combine(first, time.min))
    queryset = Ascent.objects.annotate(
        effective_end=Coalesce("actual_end_at", Now())
    ).filter(actual_start_at__isnull=False, effective_end__gte=start_at)
    if last < date.max:
        stop_at = timezone.make_aware(datetime.combine(last + timedelta(days=1), time.min))
        queryset = queryset.filter(actual_start_at__lt=stop_at)
    return queryset.order_by("actual_start_at", "pk")


@api_view(["GET"])
def climbers_by_period(request):
    climbers = Climber.objects.filter(
        participations__ascent__in=period_ascents(request)
    ).distinct()
    return Response(ClimberSerializer(climbers, many=True).data)


@api_view(["GET"])
def ascents_by_period(request):
    return Response(AscentSerializer(period_ascents(request), many=True).data)


@api_view(["GET"])
def climbers_per_mountain(request):
    rows = Mountain.objects.annotate(
        climber_count=Count(
            "ascents__participations__climber",
            filter=Q(ascents__participations__summit_reached=True),
            distinct=True,
        )
    ).values("id", "name", "country", "region", "climber_count")
    return Response(list(rows))


@api_view(["GET"])
def unattempted_mountains(request):
    attempts = Ascent.objects.filter(mountain=OuterRef("pk"), actual_start_at__isnull=False)
    return Response(MountainSerializer(Mountain.objects.filter(~Exists(attempts)), many=True).data)


@api_view(["GET"])
def ascents_per_climber(request):
    rows = (
        Participation.objects.filter(ascent__actual_start_at__isnull=False)
        .values("climber_id", "climber__full_name", "ascent__mountain_id", "ascent__mountain__name")
        .annotate(ascent_count=Count("pk"))
        .order_by("climber__full_name", "climber_id", "ascent__mountain__name", "ascent__mountain_id")
    )
    return Response([
        {
            "climber_id": row["climber_id"],
            "full_name": row["climber__full_name"],
            "mountain_id": row["ascent__mountain_id"],
            "mountain": row["ascent__mountain__name"],
            "ascent_count": row["ascent_count"],
        }
        for row in rows
    ])


@api_view(["GET"])
def ascent_report(request):
    ascents = (
        period_ascents(request).select_related("mountain", "organizer_club")
        .annotate(participant_count=Count("participations"))
        .order_by("mountain__name", "mountain_id", "actual_start_at", "pk")
    )
    mountains = []
    total = 0
    for _, group in groupby(ascents, key=lambda ascent: ascent.mountain_id):
        groups = list(group)
        mountains.append({
            "mountain": MountainSerializer(groups[0].mountain).data,
            "ascents": [{
                "id": ascent.pk,
                "organizer_club": ascent.organizer_club.name,
                "route_description": ascent.route_description,
                "actual_start_at": timezone.localtime(ascent.actual_start_at).isoformat(),
                "participant_count": ascent.participant_count,
            } for ascent in groups],
        })
        total += sum(ascent.participant_count for ascent in groups)
    return Response({"mountains": mountains, "total_participations": total})
