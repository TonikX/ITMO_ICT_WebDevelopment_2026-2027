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


class SkillLevelSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skill_levels = SkillLevelSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "skill_levels"]


class WarriorDetailSerializer(WarriorProfessionSerializer):
    skill_levels = SkillLevelSerializer(many=True, read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession",
        queryset=Profession.objects.all(),
        allow_null=True,
        required=False,
        write_only=True,
    )

    class Meta(WarriorProfessionSerializer.Meta):
        fields = WarriorProfessionSerializer.Meta.fields + [
            "profession_id",
            "skill_levels",
        ]
