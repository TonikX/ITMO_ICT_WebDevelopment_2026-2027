from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (
    SkillCreateSerializer,
    SkillSerializer,
    WarriorFullSerializer,
    WarriorProfessionSerializer,
    WarriorSerializer,
    WarriorSkillsSerializer,
)


class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response({"Skills": serializer.data})

    def post(self, request):
        serializer = SkillCreateSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            skill = serializer.save()
        return Response({"Success": f"Умение «{skill.title}» создано."})


class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorProfessionsListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").all()
    serializer_class = WarriorProfessionSerializer


class WarriorSkillsListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("skillofwarrior_set__skill").all()
    serializer_class = WarriorSkillsSerializer


class WarriorCreateAPIView(generics.CreateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorFullAPIView(generics.RetrieveAPIView):
    queryset = (
        Warrior.objects.select_related("profession")
        .prefetch_related("skillofwarrior_set__skill")
        .all()
    )
    serializer_class = WarriorFullSerializer


class WarriorDeleteAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()


class WarriorUpdateAPIView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer
