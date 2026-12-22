from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.utils import timezone

from django.db.models import Count, Q
from django.db import transaction
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

from .models import Climber, Club, Membership, Mountain, Route, RoutePoint, Team, Ascent, Incident
from .serializers import (
    ClimberSerializer,
    ClubSerializer,
    MembershipSerializer,
    MountainSerializer,
    RoutePointSerializer,
    RouteSerializer,
    TeamSerializer,
    AscentSerializer,
    AscentStartSerializer,
    AscentFinishSerializer,
    IncidentSerializer,
    PeriodSerializer,
)
from django.db.models.deletion import ProtectedError

def ascents_in_period(params):
    serializer = PeriodSerializer(data=params)
    serializer.is_valid(raise_exception=True)
    dates = serializer.validated_data

    tz = ZoneInfo("Europe/Moscow")
    start = datetime.combine(dates["date_from"], time.min, tzinfo=tz)
    end = datetime.combine(dates["date_to"], time.max, tzinfo=tz)
    now = timezone.now()

    finished = Q(actual_end__gte=start)
    ongoing = Q(actual_end__isnull=True, actual_start__lte=now)

    ascents = Ascent.objects.filter(actual_start__lte=end)
    if start > now:
        return ascents.filter(finished)
    return ascents.filter(finished | ongoing)


class MountainViewSet(viewsets.ModelViewSet):
    queryset = Mountain.objects.order_by("id")
    serializer_class = MountainSerializer
    permission_classes = [IsAdminUser]
    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "Нельзя удалить гору, у которой есть маршруты."
            })
    @action(detail=False, methods=["get"], url_path="summit-counts")
    def summit_counts(self, request):
        mountains = (
            self.get_queryset()
            .annotate(
                climber_count=Count(
                    "routes__ascents__team__memberships__climber",
                    filter=Q(
                        routes__ascents__team__memberships__outcome=(
                            Membership.Outcome.SUMMITED
                        )
                    ),
                    distinct=True,
                )
            )
            .values("id", "name", "climber_count")
        )
        return Response(list(mountains))

    @action(detail=False, methods=["get"], url_path="unclimbed")
    def unclimbed(self, request):
        mountains = self.get_queryset().exclude(
            routes__ascents__team__memberships__outcome=Membership.Outcome.SUMMITED
        )
        return Response(self.get_serializer(mountains, many=True).data)

    @action(detail=False, methods=["get"], url_path="report")
    def report(self, request):
        ascents = (
            ascents_in_period(request.query_params)
            .select_related("route", "team")
            .annotate(member_count=Count("team__memberships"))
            .order_by("actual_start", "id")
        )

        mountains = {
            mountain.id: {
                "mountain_id": mountain.id,
                "mountain_name": mountain.name,
                "groups": [],
            }
            for mountain in self.get_queryset()
        }

        total_participations = 0
        for ascent in ascents:
            mountains[ascent.route.mountain_id]["groups"].append({
                "ascent_id": ascent.id,
                "team_id": ascent.team_id,
                "team_name": ascent.team.name,
                "actual_start": ascent.actual_start,
                "member_count": ascent.member_count,
            })
            total_participations += ascent.member_count

        return Response({
            "date_from": request.query_params["date_from"],
            "date_to": request.query_params["date_to"],
            "mountains": list(mountains.values()),
            "total_participations": total_participations,
        })


class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.prefetch_related("points").order_by("id")
    serializer_class = RouteSerializer
    permission_classes = [IsAdminUser]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "Нельзя удалить маршрут, связанный с восхождениями."
            })


class RoutePointViewSet(viewsets.ModelViewSet):
    queryset = RoutePoint.objects.order_by("route_id", "position")
    serializer_class = RoutePointSerializer
    permission_classes = [IsAdminUser]

class ClubViewSet(viewsets.ModelViewSet):
    queryset = Club.objects.order_by("id")
    serializer_class = ClubSerializer
    permission_classes = [IsAdminUser]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "Нельзя удалить клуб, связанный с альпинистами или группами."
            })
    


class ClimberViewSet(viewsets.ModelViewSet):
    queryset = Climber.objects.order_by("id")
    serializer_class = ClimberSerializer
    permission_classes = [IsAdminUser]
    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "Нельзя удалить альпиниста, состоящего в группе."
            })
    @action(detail=False, methods=["get"], url_path="ascent-counts")
    def ascent_counts(self, request):
        mountain_field = "team__ascent__route__mountain_id"
        successful = (
            Membership.objects
            .filter(outcome=Membership.Outcome.SUMMITED, team__ascent__isnull=False)
            .values("climber_id", mountain_field)
            .annotate(total=Count("pk"))
        )
        counts = {
            (row["climber_id"], row[mountain_field]): row["total"]
            for row in successful
        }

        mountains = list(Mountain.objects.order_by("id").values("id", "name"))
        result = []
        for climber in self.get_queryset():
            result.append({
                "climber_id": climber.id,
                "climber_name": climber.full_name,
                "mountains": [
                    {
                        "mountain_id": mountain["id"],
                        "mountain_name": mountain["name"],
                        "ascent_count": counts.get((climber.id, mountain["id"]), 0),
                    }
                    for mountain in mountains
                ],
            })

        return Response(result)

    @action(detail=False, methods=["get"], url_path="by-period")
    def by_period(self, request):
        ascents = ascents_in_period(request.query_params)
        climbers = self.get_queryset().filter(
            memberships__team__ascent__in=ascents,
            memberships__outcome__in=[
                Membership.Outcome.STARTED,
                Membership.Outcome.SUMMITED,
                Membership.Outcome.UNSUCCESSFUL,
            ],
        ).distinct()

        return Response(self.get_serializer(climbers, many=True).data)


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.prefetch_related(
        "memberships__climber"
    ).order_by("id")
    serializer_class = TeamSerializer
    permission_classes = [IsAdminUser]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "Нельзя удалить группу, связанную с восхождением."
            })


class MembershipViewSet(viewsets.ModelViewSet):
    queryset = Membership.objects.select_related(
        "climber"
    ).order_by("id")
    serializer_class = MembershipSerializer
    permission_classes = [IsAdminUser]

    def check_team(self, team):
        if Ascent.objects.filter(
            team=team,
            actual_start__isnull=False
        ).exists():
            raise ValidationError({
                "detail": "После начала восхождения состав группы нельзя изменить."
            })

    def perform_create(self, serializer):
        self.check_team(serializer.validated_data["team"])
        serializer.save(outcome=Membership.Outcome.PLANNED)

    def perform_update(self, serializer):
        self.check_team(serializer.instance.team)

        team = serializer.validated_data.get(
            "team", serializer.instance.team
        )

        self.check_team(team)
        serializer.save(outcome=serializer.instance.outcome)

    def perform_destroy(self, instance):
        self.check_team(instance.team)

        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": "Нельзя удалить участника, связанного с происшествием."
            })

class AscentViewSet(viewsets.ModelViewSet):
    queryset = Ascent.objects.order_by("id")
    serializer_class = AscentSerializer
    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"], serializer_class=AscentStartSerializer)
    @transaction.atomic
    def start(self, request, pk=None):
        ascent = self.get_queryset().select_for_update().get(pk=self.get_object().pk)

        if ascent.actual_start is not None or ascent.outcome is not None:
            raise ValidationError("Зарегистрировать старт можно только для запланированного выхода.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        members = Membership.objects.select_for_update().filter(team_id=ascent.team_id)
        member_ids = set(members.values_list("pk", flat=True))
        started_ids = set(data["started_memberships"])

        if not started_ids.issubset(member_ids):
            raise ValidationError({
                "started_memberships": "Один или несколько участников не входят в эту группу."
            })

        members.filter(pk__in=started_ids).update(outcome=Membership.Outcome.STARTED)
        members.exclude(pk__in=started_ids).update(outcome=Membership.Outcome.ABSENT)

        ascent.actual_start = data["actual_start"]
        ascent.save(update_fields=["actual_start", "updated_at"])
        return Response(AscentSerializer(ascent).data)

    @action(detail=True, methods=["post"], serializer_class=AscentFinishSerializer)
    @transaction.atomic
    def finish(self, request, pk=None):
        ascent = self.get_queryset().select_for_update().get(pk=self.get_object().pk)

        if ascent.actual_start is None:
            raise ValidationError("Сначала зарегистрируй старт группы.")
        if ascent.actual_end is not None or ascent.outcome is not None:
            raise ValidationError("Результат этого восхождения уже зафиксирован.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        end = data["actual_end"]

        if end <= ascent.actual_start:
            raise ValidationError({
                "actual_end": "Окончание должно быть позже фактического старта."
            })

        members = {
            member.pk: member
            for member in Membership.objects.select_for_update().filter(
                team_id=ascent.team_id, outcome=Membership.Outcome.STARTED
            )
        }
        result_ids = [item["membership"] for item in data["results"]]
        if len(result_ids) != len(set(result_ids)) or set(result_ids) != set(members):
            raise ValidationError({
                "results": "Укажи ровно один результат для каждого вышедшего участника."
            })

        incidents = []
        for item in data["incidents"]:
            if item["membership"] not in members:
                raise ValidationError({
                    "incidents": "Инцидент должен относиться к участнику этого выхода."
                })
            if not ascent.actual_start <= item["occurred_at"] <= end:
                raise ValidationError({
                    "incidents": "Время инцидента должно попадать в интервал восхождения."
                })
            incidents.append(Incident(
                membership=members[item["membership"]],
                kind=item["kind"],
                occurred_at=item["occurred_at"],
                details=item["details"],
            ))

        for item in data["results"]:
            members[item["membership"]].outcome = item["outcome"]

        Membership.objects.bulk_update(list(members.values()), ["outcome"])
        Incident.objects.bulk_create(incidents)

        reached_summit = any(
            member.outcome == Membership.Outcome.SUMMITED
            for member in members.values()
        )
        ascent.outcome = (
            Ascent.Outcome.SUMMITED if reached_summit else Ascent.Outcome.UNSUCCESSFUL
        )
        ascent.actual_end = end
        ascent.group_notes = data["group_notes"]
        ascent.save(update_fields=["outcome", "actual_end", "group_notes", "updated_at"])

        return Response(AscentSerializer(ascent).data)

    @action(detail=False, methods=["get"], url_path="by-period")
    def by_period(self, request):
        ascents = ascents_in_period(request.query_params).order_by("actual_start", "id")
        return Response(self.get_serializer(ascents, many=True).data)

class IncidentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Incident.objects.select_related(
        "membership__climber", "membership__team__ascent"
    ).order_by("occurred_at", "id")
    serializer_class = IncidentSerializer
    permission_classes = [IsAdminUser]
