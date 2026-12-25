"""APIView skill exercise and generic warrior exercises."""

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from warriors.models import Skill, Warrior
from warriors.serializers import (
    SkillSerializer,
    WarriorDetailSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
)


class SkillListCreateView(APIView):
    """Implement both skill methods explicitly as requested in the first task."""

    def get(self, request):
        return Response(SkillSerializer(Skill.objects.all(), many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WarriorProfessionListView(generics.ListAPIView):
    """select_related avoids a separate profession query for each warrior."""

    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListView(generics.ListAPIView):
    """Fetch all proficiency relations and skills without an N+1 query loop."""

    queryset = Warrior.objects.prefetch_related("proficiencies__skill")
    serializer_class = WarriorSkillsSerializer


class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Nested GET and validated scalar PUT/PATCH; DELETE cascades only skills links."""

    queryset = Warrior.objects.select_related("profession").prefetch_related("proficiencies__skill")

    def get_serializer_class(self):
        return WarriorDetailSerializer if self.request.method == "GET" else WarriorSerializer
