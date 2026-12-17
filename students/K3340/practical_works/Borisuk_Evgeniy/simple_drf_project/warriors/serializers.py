"""Explicit writable and nested read representations for practice 3.2."""

from rest_framework import serializers

from warriors.models import Profession, Skill, SkillOfWarrior, Warrior


class SkillSerializer(serializers.ModelSerializer):
    """A skill has an ID and a title."""

    class Meta:
        model = Skill
        fields = ["id", "title"]


class ProfessionSerializer(serializers.ModelSerializer):
    """Include the full profession in nested responses."""

    class Meta:
        model = Profession
        fields = ["id", "title", "description"]


class ProficiencySerializer(serializers.ModelSerializer):
    """Retain both skill data and the relation's proficiency level."""

    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["id", "skill", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    """Edit scalar fields and profession by its ID."""

    class Meta:
        model = Warrior
        fields = ["id", "race", "name", "level", "profession"]


class WarriorProfessionSerializer(WarriorSerializer):
    """Warrior and profession in one HTTP response."""

    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(WarriorSerializer):
    """Warrior and skills with proficiency in one HTTP response."""

    skills = ProficiencySerializer(source="proficiencies", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "skills"]


class WarriorDetailSerializer(WarriorSkillsSerializer):
    """Full nested read representation of a single warrior."""

    profession = ProfessionSerializer(read_only=True)
