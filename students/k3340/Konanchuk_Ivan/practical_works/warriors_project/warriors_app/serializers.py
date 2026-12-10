from django.db import transaction
from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ("id", "title", "description")


class LearnedSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)
    skill_id = serializers.PrimaryKeyRelatedField(source="skill", queryset=Skill.objects.all(), write_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("skill", "skill_id", "level")


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "race", "name", "level", "profession")


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = LearnedSkillSerializer(source="warrior_skills", many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "race", "name", "level", "profession", "skills")


class WarriorSerializer(WarriorProfessionSerializer):
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession", queryset=Profession.objects.all(), required=False, allow_null=True, write_only=True,
    )
    skills = LearnedSkillSerializer(source="warrior_skills", many=True, required=False)

    class Meta(WarriorProfessionSerializer.Meta):
        fields = WarriorProfessionSerializer.Meta.fields + ("profession_id", "skills")

    def validate_skills(self, rows):
        if any("skill" not in row or "level" not in row for row in rows):
            raise serializers.ValidationError("Для каждого навыка укажите skill_id и level.")
        if len({row["skill"].pk for row in rows}) != len(rows):
            raise serializers.ValidationError("Навык указан дважды.")
        return rows

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("warrior_skills", [])
        warrior = super().create(validated_data)
        self.save_skills(warrior, skills)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("warrior_skills", None)
        warrior = super().update(instance, validated_data)
        if skills is not None:
            warrior.warrior_skills.all().delete()
            self.save_skills(warrior, skills)
        return warrior

    def save_skills(self, warrior, skills):
        SkillOfWarrior.objects.bulk_create([SkillOfWarrior(warrior=warrior, **row) for row in skills])
