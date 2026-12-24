from django.db.models import Prefetch
from django.urls import include, path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import mixins, permissions, viewsets
from rest_framework.routers import SimpleRouter

from .models import Profession, Skill, Warrior, WarriorSkill
from .serializers import ProfessionSerializer, SkillSerializer, WarriorSerializer


class Skills(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        return Response(SkillSerializer(Skill.objects.order_by("id"), many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class Professions(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Profession.objects.order_by("id")
    serializer_class = ProfessionSerializer
    permission_classes = [permissions.IsAdminUser]


class Warriors(viewsets.ModelViewSet):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        Prefetch("skill_levels", queryset=WarriorSkill.objects.select_related("skill").order_by("id")),
    ).order_by("id")
    serializer_class = WarriorSerializer
    permission_classes = [permissions.IsAdminUser]


router = SimpleRouter()
router.register("professions", Professions)
router.register("warriors", Warriors)
urlpatterns = [path("skills/", Skills.as_view()), path("", include(router.urls))]
