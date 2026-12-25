from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "title"]


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "title", "description"]


class SkillOfWarriorSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class WarriorEditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorProfessionSerializer(WarriorEditSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(WarriorEditSerializer):
    skills = SkillOfWarriorSerializer(source="skill_levels", many=True, read_only=True)

    class Meta(WarriorEditSerializer.Meta):
        fields = [*WarriorEditSerializer.Meta.fields, "skills"]


class WarriorDetailSerializer(WarriorSkillsSerializer):
    profession = ProfessionSerializer(read_only=True)
