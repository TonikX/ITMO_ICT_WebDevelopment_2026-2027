from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ("id", "title", "description")


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ("id", "title")


class WarriorSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("skill", "level")


class WarriorWithProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    race_display = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "race_display", "level", "profession")


class WarriorWithSkillsSerializer(serializers.ModelSerializer):
    skills = WarriorSkillSerializer(source="skill_links", many=True, read_only=True)
    race_display = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "race_display", "level", "skills")


class WarriorDetailSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    skills = WarriorSkillSerializer(source="skill_links", many=True, read_only=True)
    race_display = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = (
            "id",
            "name",
            "race",
            "race_display",
            "level",
            "profession",
            "skills",
        )


class WarriorUpdateSerializer(serializers.ModelSerializer):
    profession = serializers.PrimaryKeyRelatedField(
        queryset=Profession.objects.all(),
        allow_null=True,
        required=False,
    )

    class Meta:
        model = Warrior
        fields = ("name", "race", "level", "profession")
