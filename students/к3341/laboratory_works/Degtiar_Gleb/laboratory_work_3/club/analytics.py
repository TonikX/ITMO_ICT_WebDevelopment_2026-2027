from django.db.models import Count, Q
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Mountain, Ascent, Climber
from .serializers import MountainSerializer, AscentSerializer, ClimberSerializer


class Period(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()

    def validate(self, values):
        if values["end"] < values["start"]:
            raise serializers.ValidationError("Конец периода предшествует началу.")
        return values


def during(request):
    period = Period(data=request.query_params)
    period.is_valid(raise_exception=True)
    start, end = period.validated_data.values()
    return Ascent.objects.filter(actual_start__date__lte=end).filter(
        Q(actual_end__date__gte=start) | Q(actual_end__isnull=True))


@api_view(["GET"])
def climbers(request):
    rows = Climber.objects.filter(ascents__in=during(request)).distinct()
    return Response(ClimberSerializer(rows, many=True).data)


@api_view(["GET"])
def groups(request):
    return Response(AscentSerializer(during(request).prefetch_related("members"), many=True).data)


@api_view(["GET"])
def visitors(request):
    return Response(Mountain.objects.values("id", "name").annotate(
        visitors=Count("ascents__members", distinct=True, filter=Q(ascents__actual_start__isnull=False))))


@api_view(["GET"])
def unvisited(request):
    rows = Mountain.objects.exclude(ascents__actual_start__isnull=False)
    return Response(MountainSerializer(rows, many=True).data)


@api_view(["GET"])
def counts(request):
    mountains = list(Mountain.objects.values("id", "name"))
    grouped = Ascent.objects.filter(actual_start__isnull=False).values("members", "mountain").annotate(n=Count("id"))
    totals = {(row["members"], row["mountain"]): row["n"] for row in grouped}
    return Response([{"climber": climber, "mountain": mountain, "count": totals.get((climber["id"], mountain["id"]), 0)}
                     for climber in Climber.objects.values("id", "name") for mountain in mountains])


@api_view(["GET"])
def report(request):
    peaks = {p.pk: {"mountain": p.name, "id": p.pk, "groups": []} for p in Mountain.objects.order_by("name", "id")}
    total = 0
    for ascent in during(request).annotate(size=Count("members")).order_by("actual_start", "id"):
        peaks[ascent.mountain_id]["groups"].append({"id": ascent.pk, "group": ascent.group_name,
            "start": ascent.actual_start, "members": ascent.size})
        total += ascent.size
    return Response({"mountains": list(peaks.values()), "total_participations": total})
