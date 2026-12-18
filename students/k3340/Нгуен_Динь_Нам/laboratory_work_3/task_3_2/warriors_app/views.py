from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from .models import Skill, Warrior
from .serializers import (
    SkillSerializer,
    WarriorSerializer,
    WarriorProfessionSerializer,
    WarriorSkillSerializer,
    WarriorDetailSerializer
)

class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)

        return Response({"Skills": serializer.data})

class SkillCreateView(APIView):
    def post(self, request):
        skill = request.data.get("skill")

        serializer = SkillSerializer(data=skill)
        serializer.is_valid(raise_exception=True)
        skill_saved = serializer.save()

        return Response(
            {
                "Success": f"Skill '{skill_saved.title}' created successfully."
            },
            status=status.HTTP_201_CREATED
        )

class WarriorProfessionListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.select_related(
        "profession"
    ).prefetch_related("skill").order_by("id")

    serializer_class = WarriorProfessionSerializer

class WarriorSkillListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("skill").order_by("id")
    serializer_class = WarriorSkillSerializer

class WarriorDetailAPIView(generics.RetrieveAPIView):
    queryset = Warrior.objects.select_related(
        "profession"
    ).prefetch_related("skill")

    serializer_class = WarriorDetailSerializer

class WarriorDeleteAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer

class WarriorUpdateAPIView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer