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


class SkillOfWarriorSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("skill", "level")


class WarriorSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession", queryset=Profession.objects.all(),
        write_only=True, required=False, allow_null=True,
    )
    skills = SkillOfWarriorSerializer(source="skill_levels", many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "race", "name", "level", "profession", "profession_id", "skills")


class WarriorProfessionSerializer(WarriorSerializer):
    class Meta(WarriorSerializer.Meta):
        fields = ("id", "race", "name", "level", "profession", "profession_id")


class WarriorSkillSerializer(WarriorSerializer):
    class Meta(WarriorSerializer.Meta):
        fields = ("id", "race", "name", "level", "skills")
