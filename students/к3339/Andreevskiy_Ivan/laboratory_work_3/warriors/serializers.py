from django.db import transaction
from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "title", "description"]


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "title"]


class MasterySerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["id", "skill", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession",
        queryset=Profession.objects.all(),
        allow_null=True,
        required=False,
        write_only=True,
    )
    skill = SkillSerializer(many=True, read_only=True)
    masteries = MasterySerializer(many=True, read_only=True)
    skill_ids = serializers.PrimaryKeyRelatedField(
        source="skill", many=True, queryset=Skill.objects.all(), write_only=True, required=False
    )
    race_display = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = [
            "id",
            "name",
            "race",
            "race_display",
            "level",
            "profession",
            "profession_id",
            "skill",
            "skill_ids",
            "masteries",
        ]

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("skill", [])
        warrior = Warrior.objects.create(**validated_data)
        warrior.skill.set(skills, through_defaults={"level": 0})
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("skill", None)
        instance = super().update(instance, validated_data)
        if skills is not None:
            instance.skill.set(skills, through_defaults={"level": 0})
        return instance


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(many=True, read_only=True)
    masteries = MasterySerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "skill", "masteries"]
