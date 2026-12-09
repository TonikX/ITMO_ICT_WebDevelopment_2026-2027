from rest_framework import viewsets, status
from rest_framework.response import Response
from django.db.models.deletion import ProtectedError
from .models import Club, Climber, Mountain, Ascent, Participation
from .serializers import ClubSerializer, ClimberSerializer, MountainSerializer, AscentSerializer, ParticipationSerializer


class ClubDataViewSet(viewsets.ModelViewSet):
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({"detail": "Объект используется в других записях."}, status=status.HTTP_409_CONFLICT)


class ClubViewSet(ClubDataViewSet):
    queryset = Club.objects.prefetch_related("climbers")
    serializer_class = ClubSerializer


class ClimberViewSet(ClubDataViewSet):
    queryset = Climber.objects.all()
    serializer_class = ClimberSerializer


class MountainViewSet(ClubDataViewSet):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer


class AscentViewSet(ClubDataViewSet):
    queryset = Ascent.objects.prefetch_related("members")
    serializer_class = AscentSerializer


class ParticipationViewSet(ClubDataViewSet):
    queryset = Participation.objects.all()
    serializer_class = ParticipationSerializer
