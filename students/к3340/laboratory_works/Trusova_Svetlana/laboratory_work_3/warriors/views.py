from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, Warrior
from .serializers import (ByProfession, BySkill, ProfessionSerializer,
                          SkillSerializer, WarriorSerializer)


class Skills(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.order_by("pk"), many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class Professions(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("pk")
    serializer_class = ProfessionSerializer


class Warriors(generics.ListCreateAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        "masteries__skill").order_by("pk")
    serializer_class = WarriorSerializer


class Detail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warriors.queryset
    serializer_class = WarriorSerializer


class WithProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession").order_by("pk")
    serializer_class = ByProfession


class WithSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("masteries__skill").order_by("pk")
    serializer_class = BySkill
