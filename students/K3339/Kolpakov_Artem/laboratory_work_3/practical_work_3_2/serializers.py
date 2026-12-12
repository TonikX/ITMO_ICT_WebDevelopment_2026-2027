from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Profession, Skill, SkillOfWarrior, Warrior


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = "__all__"


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"


class SkillOfWarriorSerializer(serializers.ModelSerializer):
    skill_info = SkillSerializer(source="skill", read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["id", "warrior", "skill", "skill_info", "level"]
        validators = [UniqueTogetherValidator(
            queryset=SkillOfWarrior.objects.all(), fields=["warrior", "skill"],
        )]


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "race", "name", "level", "profession"]


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillSerializer(WarriorSerializer):
    skills = SkillOfWarriorSerializer(source="warrior_skills", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = ["id", "race", "name", "level", "profession", "skills"]


class WarriorDetailSerializer(WarriorSkillSerializer):
    profession_info = ProfessionSerializer(source="profession", read_only=True)

    class Meta(WarriorSkillSerializer.Meta):
        fields = WarriorSkillSerializer.Meta.fields + ["profession_info"]
