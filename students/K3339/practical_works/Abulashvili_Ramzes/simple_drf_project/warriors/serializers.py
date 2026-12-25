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


class SkillLevelSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class SkillAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillOfWarrior
        fields = ["id", "warrior", "skill", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(WarriorSerializer):
    skills = SkillLevelSerializer(source="skill_levels", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "skills"]


class WarriorDetailSerializer(WarriorProfessionSerializer):
    skills = SkillLevelSerializer(source="skill_levels", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "skills"]
