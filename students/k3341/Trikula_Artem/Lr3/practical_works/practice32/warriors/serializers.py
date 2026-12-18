from rest_framework import serializers

from .models import Profession, Skill, Warrior, WarriorSkill


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ("id", "title", "description")


class WarriorSkillSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="skill_id", read_only=True)
    title = serializers.CharField(source="skill.title", read_only=True)

    class Meta:
        model = WarriorSkill
        fields = ("id", "title", "level")


class WarriorWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession")


class WarriorProfessionSerializer(WarriorWriteSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = WarriorSkillSerializer(source="skill_levels", many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "skills")


class WarriorDetailSerializer(WarriorSkillsSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta(WarriorSkillsSerializer.Meta):
        fields = (*WarriorSkillsSerializer.Meta.fields, "profession")
