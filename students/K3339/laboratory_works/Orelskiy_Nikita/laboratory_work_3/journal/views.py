from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Prefetch, ProtectedError
from rest_framework import serializers, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import SAFE_METHODS, AllowAny, BasePermission, IsAdminUser
from rest_framework.response import Response

from .models import Ascent, Climber, Club, Mountain, Participation, Section
from .serializers import (
    AscentSerializer,
    ClimberSerializer,
    ClubSerializer,
    FinishSerializer,
    MountainDetailSerializer,
    MountainSerializer,
    SectionSerializer,
    StartSerializer,
)


@api_view(["GET"])
@permission_classes([AllowAny])
def index(request):
    return Response(
        {
            "name": "Журнал восхождений",
            "registration": "/api/auth/users/",
            "login": "/api/auth/token/login/",
            "mountains": "/api/mountains/",
            "ascents": "/api/ascents/",
            "report": "/api/report/",
        }
    )


class StaffOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_staff or request.method in SAFE_METHODS
        )


class DirectoryViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Эта запись используется в журнале. Удаление невозможно."},
                status=409,
            )


class ClubViewSet(DirectoryViewSet):
    serializer_class = ClubSerializer
    queryset = Club.objects.order_by("name", "pk")


def by_club(items, params):
    if "club" in params:
        number = serializers.IntegerField(
            max_value=9223372036854775807, min_value=1
        ).run_validation(params["club"])
        return items.filter(club_id=number)
    return items


class SectionViewSet(DirectoryViewSet):
    serializer_class = SectionSerializer

    def get_queryset(self):
        return by_club(
            Section.objects.select_related("club").order_by("name", "pk"),
            self.request.query_params,
        )


class ClimberViewSet(DirectoryViewSet):
    serializer_class = ClimberSerializer

    def get_queryset(self):
        params = self.request.query_params
        people = Climber.objects.select_related("club", "user").order_by("full_name", "pk")
        return by_club(people, params).filter(full_name__icontains=params.get("search", ""))


@api_view(["GET"])
@permission_classes([IsAdminUser])
def accounts(request):
    return Response(
        User.objects.filter(is_active=True).order_by("username").values("id", "username")
    )


def journal():
    people = Participation.objects.select_related("climber").order_by(
        "-is_leader", "climber__full_name", "pk"
    )
    return (
        Ascent.objects.select_related("section", "mountain")
        .prefetch_related(Prefetch("participants", queryset=people))
        .order_by("-planned_start", "pk")
    )


class MountainViewSet(DirectoryViewSet):
    permission_classes = [StaffOrReadOnly]
    queryset = Mountain.objects.order_by("name", "pk")

    def get_queryset(self):
        if self.action == "retrieve":
            return self.queryset.prefetch_related(Prefetch("ascents", queryset=journal()))
        return super().get_queryset()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return MountainDetailSerializer
        return MountainSerializer


class AscentFilters(serializers.Serializer):
    date = serializers.DateField(required=False)
    status = serializers.ChoiceField(choices=Ascent.Status.choices, required=False)
    mountain = serializers.IntegerField(
        max_value=9223372036854775807, min_value=1, required=False
    )
    climber = serializers.IntegerField(
        max_value=9223372036854775807, min_value=1, required=False
    )
    section = serializers.IntegerField(
        max_value=9223372036854775807, min_value=1, required=False
    )
    mine = serializers.BooleanField(required=False)


class AscentViewSet(viewsets.ModelViewSet):
    permission_classes = [StaffOrReadOnly]
    serializer_class = AscentSerializer
    queryset = Ascent.objects.all()

    def get_queryset(self):
        if self.request.method not in SAFE_METHODS:
            return self.queryset.select_for_update()
        items = journal()
        if self.action != "list":
            return items
        filters = AscentFilters(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        data = filters.validated_data
        if not self.request.user.is_staff and ("climber" in data or "section" in data):
            raise PermissionDenied()
        if data.get("mine"):
            items = items.filter(climbers__user=self.request.user)
        if "date" in data:
            items = items.filter(
                planned_start__date__lte=data["date"], planned_end__date__gte=data["date"]
            )
        if "climber" in data:
            items = items.filter(climbers=data["climber"])
        for key in ["status", "mountain", "section"]:
            if key in data:
                items = items.filter(**{key: data[key]})
        return items

    def require_status(self, expected):
        ascent = self.get_object()
        if ascent.status != expected:
            raise ValidationError(
                {"detail": "Действие недоступно при текущем статусе восхождения."}
            )
        return ascent

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.require_status(Ascent.Status.PLANNED)
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        self.require_status(Ascent.Status.PLANNED)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def start(self, request, pk=None):
        ascent = self.require_status(Ascent.Status.PLANNED)
        form = StartSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        leader = form.validated_data["leader"]
        if not ascent.participants.filter(climber_id=leader).update(is_leader=True):
            raise ValidationError({"leader": "Выберите руководителя из состава отделения."})
        ascent.actual_start = form.validated_data["actual_start"]
        ascent.status = Ascent.Status.ACTIVE
        ascent.save()
        return Response(self.get_serializer(ascent).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        ascent = self.require_status(Ascent.Status.PLANNED)
        ascent.status = Ascent.Status.CANCELLED
        ascent.save(update_fields=["status"])
        return Response(self.get_serializer(ascent).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def finish(self, request, pk=None):
        ascent = self.require_status(Ascent.Status.ACTIVE)
        form = FinishSerializer(ascent, data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        for row in data["participants"]:
            ascent.participants.filter(climber_id=row["climber"]).update(
                individual_success=row["individual_success"],
                incident_type=row.get("incident_type") or None,
                incident_description=row.get("incident_description") or None,
            )
        ascent.actual_end = data["actual_end"]
        ascent.group_success = data["group_success"]
        ascent.group_note = data.get("group_note") or None
        ascent.status = Ascent.Status.COMPLETED
        ascent.save()
        return Response(self.get_serializer(ascent).data)
