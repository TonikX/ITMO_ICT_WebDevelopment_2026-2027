from django.db import transaction
from rest_framework import mixins, serializers, viewsets

from .models import Profession, Skill, Warrior, WarriorSkill


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ("id", "title", "description")


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")


class WarriorSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)
    skill_id = serializers.PrimaryKeyRelatedField(
        source="skill", queryset=Skill.objects.all(), write_only=True
    )

    class Meta:
        model = WarriorSkill
        fields = ("skill", "skill_id", "level")


class WarriorSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession",
        queryset=Profession.objects.all(),
        write_only=True,
        required=False,
        allow_null=True,
    )
    skills = WarriorSkillSerializer(source="skill_levels", many=True, required=False)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession", "profession_id", "skills")

    def validate_skills(self, rows):
        if any("skill" not in row or "level" not in row for row in rows):
            raise serializers.ValidationError("Для каждого навыка укажите skill_id и level.")
        if len({row["skill"].pk for row in rows}) != len(rows):
            raise serializers.ValidationError("Навыки воина не должны повторяться.")
        return rows

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("skill_levels", [])
        warrior = super().create(validated_data)
        WarriorSkill.objects.bulk_create([WarriorSkill(warrior=warrior, **row) for row in skills])
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("skill_levels", None)
        warrior = super().update(instance, validated_data)
        if skills is not None:
            warrior.skill_levels.all().delete()
            WarriorSkill.objects.bulk_create(
                [WarriorSkill(warrior=warrior, **row) for row in skills]
            )
        return warrior


class CatalogViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    pass


class ProfessionViewSet(CatalogViewSet):
    queryset = Profession.objects.order_by("pk")
    serializer_class = ProfessionSerializer


class SkillViewSet(CatalogViewSet):
    queryset = Skill.objects.order_by("pk")
    serializer_class = SkillSerializer


class WarriorViewSet(viewsets.ModelViewSet):
    queryset = (
        Warrior.objects.order_by("pk")
        .select_related("profession")
        .prefetch_related("skill_levels__skill")
    )
    serializer_class = WarriorSerializer
