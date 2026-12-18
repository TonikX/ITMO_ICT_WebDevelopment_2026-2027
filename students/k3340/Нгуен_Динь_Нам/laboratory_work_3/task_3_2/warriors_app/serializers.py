from rest_framework import serializers
from .models import Warrior, Profession, Skill

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")

class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ("id", "title", "description")

class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = (
            "id",
            "race",
            "name",
            "level",
            "profession",
            "skill"
        )
        read_only_fields = ("skill",)

class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)

class WarriorSkillSerializer(WarriorSerializer):
    skill = SkillSerializer(many=True, read_only=True)

class WarriorDetailSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)
    skill = SkillSerializer(many=True, read_only=True)