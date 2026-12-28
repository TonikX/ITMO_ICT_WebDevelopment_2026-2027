from django.db.models import Prefetch, ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.response import Response

from .models import Ascent, Climber, Club, Mountain, Participation
from .serializers import (
    AscentDetailSerializer,
    AscentSerializer,
    ClimberSerializer,
    ClubSerializer,
    MountainDetailSerializer,
    MountainSerializer,
    ParticipationSerializer,
)


class ReadOrManage(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.method in permissions.SAFE_METHODS or request.user.is_staff
        )


class CatalogViewSet(viewsets.ModelViewSet):
    permission_classes = [ReadOrManage]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Эта запись используется в других данных."},
                status=status.HTTP_409_CONFLICT,
            )


class ClubViewSet(CatalogViewSet):
    queryset = Club.objects.all()
    serializer_class = ClubSerializer
    search_fields = ["name", "city", "country"]


class ClimberViewSet(CatalogViewSet):
    queryset = Climber.objects.all()
    serializer_class = ClimberSerializer
    search_fields = ["full_name", "club__name"]


class MountainViewSet(CatalogViewSet):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer
    search_fields = ["name", "country", "region"]

    def get_queryset(self):
        if self.action == "retrieve":
            return self.queryset.prefetch_related("ascents")
        return super().get_queryset()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return MountainDetailSerializer
        return super().get_serializer_class()


class AscentViewSet(CatalogViewSet):
    queryset = Ascent.objects.all()
    serializer_class = AscentSerializer
    search_fields = ["mountain__name", "organizer_club__name", "route_description"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            return queryset.prefetch_related(
                Prefetch("participations", queryset=Participation.objects.select_related("climber"))
            )
        if self.action in {"update", "partial_update", "destroy"}:
            return queryset.select_for_update()
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return AscentDetailSerializer
        return super().get_serializer_class()


class ParticipationViewSet(CatalogViewSet):
    queryset = Participation.objects.all()
    serializer_class = ParticipationSerializer

    def get_object(self):
        participation = super().get_object()
        if self.request.method in permissions.SAFE_METHODS:
            return participation

        ascent = get_object_or_404(
            Ascent.objects.select_for_update(), pk=participation.ascent_id
        )
        participation = get_object_or_404(Participation, pk=participation.pk)
        participation.ascent = ascent
        return participation

    def perform_destroy(self, instance):
        if instance.ascent.actual_end_at:
            raise serializers.ValidationError(
                {"ascent": "Из завершённого восхождения нельзя удалить участника."}
            )
        instance.delete()
