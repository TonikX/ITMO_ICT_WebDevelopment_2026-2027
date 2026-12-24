from rest_framework import viewsets, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404

from .models import Club, User, Mountain, AscentStatus, Incident, Ascent, AscentParticipant
from .serializers import (
    ClubSerializer, MountainSerializer, AscentStatusSerializer, IncidentSerializer,
    AscentSerializer, AscentDetailSerializer, AscentParticipantSerializer, UserSerializer
)


# crud операции
class ClubViewSet(viewsets.ModelViewSet):
    queryset = Club.objects.all()
    serializer_class = ClubSerializer


class MountainViewSet(viewsets.ModelViewSet):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer


class AscentStatusViewSet(viewsets.ModelViewSet):
    queryset = AscentStatus.objects.all()
    serializer_class = AscentStatusSerializer


class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.all()
    serializer_class = IncidentSerializer


class AscentParticipantViewSet(viewsets.ModelViewSet):
    queryset = AscentParticipant.objects.all()
    serializer_class = AscentParticipantSerializer


# восхождения
class AscentViewSet(viewsets.ModelViewSet):
    queryset = Ascent.objects.all()

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return AscentDetailSerializer
        return AscentSerializer


# вложенные объекты для связи один-ко-многим
# вывод горы и всех ее восхождений 1:N
class MountainAscentsAPIView(generics.RetrieveAPIView):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer

    def retrieve(self, request, *args, **kwargs):
        mountain = self.get_object()
        ascents = mountain.ascents.all()

        data = {
            "mountain": MountainSerializer(mountain).data,
            "ascents": AscentSerializer(ascents, many=True).data
        }
        return Response(data)


# аналитические запросы
# 1. список альпинистов за интервал дат
class AlpinistsByPeriodAPIView(APIView):
    def get(self, request):
        start_date = request.query_params.get('start')
        end_date = request.query_params.get('end')

        if not start_date or not end_date:
            return Response({"error": "Укажите параметры start и end в формате YYYY-MM-DD"}, status=400)
        alpinists = User.objects.filter(
            role='alpinist',
            ascents__ascent__actual_start__range=[start_date, end_date]
        ).distinct()

        return Response(UserSerializer(alpinists, many=True).data)


# 2. список восхождений за период
class AscentsByPeriodAPIView(generics.ListAPIView):
    serializer_class = AscentDetailSerializer

    def get_queryset(self):
        start_date = self.request.query_params.get('start')
        end_date = self.request.query_params.get('end')
        if start_date and end_date:
            return Ascent.objects.filter(actual_start__range=[start_date, end_date])
        return Ascent.objects.none()


# 3. сколько альпинистов побывали на каждой горе
class AlpinistsCountByMountainAPIView(APIView):
    def get(self, request):
        mountains = Mountain.objects.annotate(
            alpinists_count=Count('ascents__participants__user', distinct=True)
        ).values('name', 'alpinists_count')

        return Response(mountains)


# 4. вершины, на которых не было восхождений
class MountainsWithoutAscentsAPIView(generics.ListAPIView):
    serializer_class = MountainSerializer
    queryset = Mountain.objects.filter(ascents__isnull=True)


# 5. количество восхождений каждого альпиниста на каждую гору
class AlpinistAscentsCountAPIView(APIView):
    def get(self, request):
        data = AscentParticipant.objects.values('user__full_name', 'ascent__mountain__name').annotate(count=Count('id'))
        return Response(data)


# отчет: для каждой горы - хронологический список групп и общее число участников
class MountainReportAPIView(APIView):
    def get(self, request, mountain_id):
        mountain = get_object_or_404(Mountain, id=mountain_id)

        ascents = mountain.ascents.all().order_by('planned_start')

        report = []
        total_participants = 0

        for ascent in ascents:
            participants_count = ascent.participants.count()
            total_participants += participants_count

            report.append({
                "ascent_id": ascent.id,
                "planned_start": ascent.planned_start,
                "status": ascent.status.name,
                "participants_count": participants_count
            })

        return Response({
            "mountain": mountain.name,
            "total_ascents": len(report),
            "total_participants_overall": total_participants,
            "detailed_groups": report
        })
