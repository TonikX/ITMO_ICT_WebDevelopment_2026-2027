from django.db import transaction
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


class AbilitySerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="skill_id", read_only=True)
    title = serializers.CharField(source="skill.title", read_only=True)
    skill = serializers.PrimaryKeyRelatedField(queryset=Skill.objects.all(), write_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("id", "title", "skill", "level")

    def validate(self, attrs):
        if "skill" not in attrs or "level" not in attrs:
            raise serializers.ValidationError("Укажите навык и уровень владения.")
        return attrs


class WarriorBaseSerializer(serializers.ModelSerializer):
    race_name = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "race_name", "level")


class WarriorProfessionSerializer(WarriorBaseSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta(WarriorBaseSerializer.Meta):
        fields = WarriorBaseSerializer.Meta.fields + ("profession",)


class WarriorSkillsSerializer(WarriorBaseSerializer):
    skills = AbilitySerializer(source="abilities", many=True, read_only=True)

    class Meta(WarriorBaseSerializer.Meta):
        fields = WarriorBaseSerializer.Meta.fields + ("profession", "skills")


class WarriorSerializer(WarriorProfessionSerializer):
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession", queryset=Profession.objects.all(),
        allow_null=True, required=False, write_only=True,
    )
    skills = AbilitySerializer(source="abilities", many=True, required=False)

    class Meta(WarriorProfessionSerializer.Meta):
        fields = WarriorProfessionSerializer.Meta.fields + ("profession_id", "skills")

    def validate_skills(self, abilities):
        ids = [row["skill"].pk for row in abilities]
        if len(set(ids)) != len(ids):
            raise serializers.ValidationError("Нельзя назначить один навык дважды.")
        return abilities

    @transaction.atomic
    def create(self, validated_data):
        abilities = validated_data.pop("abilities", [])
        warrior = Warrior.objects.create(**validated_data)
        for row in abilities:
            SkillOfWarrior.objects.create(warrior=warrior, **row)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        abilities = validated_data.pop("abilities", None)
        warrior = super().update(instance, validated_data)
        if abilities is not None:
            warrior.abilities.all().delete()
            for row in abilities:
                SkillOfWarrior.objects.create(warrior=warrior, **row)
        return warrior
