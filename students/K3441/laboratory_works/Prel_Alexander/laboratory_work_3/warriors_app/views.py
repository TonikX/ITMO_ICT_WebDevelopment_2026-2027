from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from api_common.permissions import ReadAuthenticatedWriteStaff
from .models import Profession, Skill, Warrior
from .serializers import (
    ProfessionSerializer,
    SkillSerializer,
    WarriorSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
)


class SkillAPIView(APIView):
    """Практика 3.2: GET и POST навыков через APIView."""

    permission_classes = [ReadAuthenticatedWriteStaff]

    def get(self, request):
        paginator = PageNumberPagination()
        items = paginator.paginate_queryset(Skill.objects.all(), request, view=self)
        return paginator.get_paginated_response(SkillSerializer(items, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class SkillDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [ReadAuthenticatedWriteStaff]


class ProfessionViewSet(viewsets.ModelViewSet):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer
    permission_classes = [ReadAuthenticatedWriteStaff]
    search_fields = ["title"]
    ordering_fields = ["id", "title"]


class WarriorViewSet(viewsets.ModelViewSet):
    """CRUD воинов, вложенная профессия (1:N) и навыки с уровнями (M:N)."""

    queryset = Warrior.objects.select_related("profession").prefetch_related("abilities__skill")
    serializer_class = WarriorSerializer
    permission_classes = [ReadAuthenticatedWriteStaff]
    search_fields = ["name"]
    ordering_fields = ["id", "name", "level"]

    @action(detail=False, url_path="with-professions", serializer_class=WarriorProfessionSerializer)
    def with_professions(self, request):
        return self.list(request)

    @action(detail=False, url_path="with-skills", serializer_class=WarriorSkillsSerializer)
    def with_skills(self, request):
        return self.list(request)
