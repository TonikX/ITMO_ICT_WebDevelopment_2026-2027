from django.db import transaction
from rest_framework import serializers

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
    title = serializers.CharField(source="skill.title", read_only=True)

    class Meta:
        model = WarriorSkill
        fields = ("skill", "title", "level")


class WarriorSerializer(serializers.ModelSerializer):
    profession_info = ProfessionSerializer(source="profession", read_only=True)
    skills = WarriorSkillSerializer(source="skill_levels", many=True, required=False)
    race_label = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "race_label", "level", "profession", "profession_info", "skills")

    def validate_skills(self, skills):
        if len({item["skill"].pk for item in skills}) != len(skills):
            raise serializers.ValidationError("Умение не может повторяться.")
        return skills

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("skill_levels", [])
        warrior = super().create(validated_data)
        WarriorSkill.objects.bulk_create(WarriorSkill(warrior=warrior, **item) for item in skills)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("skill_levels", None)
        instance = Warrior.objects.select_for_update().get(pk=instance.pk)
        warrior = super().update(instance, validated_data)
        if skills is not None:
            warrior.skill_levels.all().delete()
            WarriorSkill.objects.bulk_create(WarriorSkill(warrior=warrior, **item) for item in skills)
        return warrior
