from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SkillOfWarrior, Warrior
from .serializers import (
    WarriorDetailSerializer,
    WarriorUpdateSerializer,
    WarriorWithProfessionSerializer,
    WarriorWithSkillsSerializer,
)


class WarriorsWithProfessionsAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.select_related("profession").order_by("pk")
        data = WarriorWithProfessionSerializer(warriors, many=True).data
        return Response({"warriors": data})


class WarriorsWithSkillsAPIView(APIView):
    def get(self, request):
        warriors = Warrior.objects.prefetch_related(
            Prefetch(
                "skill_links",
                queryset=SkillOfWarrior.objects.select_related("skill"),
            )
        ).order_by("pk")
        data = WarriorWithSkillsSerializer(warriors, many=True).data
        return Response({"warriors": data})


class WarriorDetailAPIView(APIView):
    def get_warrior(self, pk):
        queryset = Warrior.objects.select_related("profession").prefetch_related(
            Prefetch(
                "skill_links",
                queryset=SkillOfWarrior.objects.select_related("skill"),
            )
        )
        return get_object_or_404(queryset, pk=pk)

    def get(self, request, pk):
        warrior = self.get_warrior(pk)
        return Response(WarriorDetailSerializer(warrior).data)

    def put(self, request, pk):
        return self.update_warrior(request, pk)

    def patch(self, request, pk):
        return self.update_warrior(request, pk, partial=True)

    def update_warrior(self, request, pk, partial=False):
        warrior = self.get_warrior(pk)
        serializer = WarriorUpdateSerializer(
            warrior,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        warrior = self.get_warrior(pk)
        return Response(WarriorDetailSerializer(warrior).data)

    def delete(self, request, pk):
        warrior = self.get_warrior(pk)
        warrior.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
