from rest_framework import generics, serializers, viewsets
from .models import Profession, Skill, Warrior, SkillOfWarrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = "__all__"


class SkillLevelSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    profession_detail = ProfessionSerializer(source="profession", read_only=True)
    skills_detail = SkillLevelSerializer(
        source="skill_levels", many=True, read_only=True
    )

    class Meta:
        model = Warrior
        fields = [
            "id",
            "name",
            "race",
            "level",
            "profession",
            "profession_detail",
            "skills",
            "skills_detail",
        ]


class SkillListCreate(generics.ListCreateAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class WarriorViewSet(viewsets.ModelViewSet):
    queryset = (
        Warrior.objects.select_related("profession")
        .prefetch_related("skill_levels__skill")
        .all()
    )
    serializer_class = WarriorSerializer
