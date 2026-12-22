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


class SkillLevelSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("skill", "level")


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession")


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = SkillLevelSerializer(source="skill_links", many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "skills")


class WarriorDetailSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    skills = SkillLevelSerializer(source="skill_links", many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession", "skills")


class WarriorWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession")
