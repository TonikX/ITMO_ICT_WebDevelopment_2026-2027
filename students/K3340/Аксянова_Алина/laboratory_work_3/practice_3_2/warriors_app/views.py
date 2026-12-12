from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Warrior, Skill
from .serializers import WarriorSerializer, SkillSerializer

from rest_framework import generics

from .serializers import (
    WarriorProfessionSerializer,
    WarriorSkillsSerializer,
    WarriorFullSerializer
)


class WarriorAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.all()
        serializer = WarriorSerializer(warriors, many=True)
        return Response({"Warriors": serializer.data})


class SkillAPIView(APIView):

    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)

        if serializer.is_valid(raise_exception=True):
            serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)

class WarriorProfessionsAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSkillsSerializer


class WarriorDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.all()

    def get_serializer_class(self):
        if self.request.method == "GET":
            return WarriorFullSerializer
        return WarriorSerializer
