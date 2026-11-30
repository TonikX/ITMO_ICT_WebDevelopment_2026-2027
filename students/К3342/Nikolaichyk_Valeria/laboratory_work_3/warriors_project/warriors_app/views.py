from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics

from .models import Warrior, SkillOfWarrior
from .serializers import (
    SkillSerializer,
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
    WarriorDetailSerializer,
    WarriorUpdateSerializer,
)


class SkillListView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class WarriorProfessionListView(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession').all()
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('skills').all()
    serializer_class = WarriorSkillsSerializer


class WarriorDetailView(generics.RetrieveAPIView):
    queryset = Warrior.objects.select_related(
        'profession'
    ).prefetch_related('skills').all()
    serializer_class = WarriorDetailSerializer
    lookup_field = 'id'


class WarriorDeleteView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()
    lookup_field = 'id'


class WarriorUpdateView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorUpdateSerializer
    lookup_field = 'id'