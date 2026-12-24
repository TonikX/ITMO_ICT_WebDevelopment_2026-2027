from typing import Any

from django.db import transaction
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


class AbilitySerializer(serializers.ModelSerializer):
    level = serializers.IntegerField(min_value=0, max_value=2147483647, required=True)

    title = serializers.CharField(source="skill.title", read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "title", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    level = serializers.IntegerField(min_value=0, max_value=2147483647, required=False)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(WarriorSerializer):
    skills = AbilitySerializer(source="abilities", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "skills"]


class WarriorDetailSerializer(WarriorSkillsSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession",
        queryset=Profession.objects.all(),
        allow_null=True,
        write_only=True,
        required=False,
    )
    skills = AbilitySerializer(source="abilities", many=True, required=False)

    class Meta(WarriorSkillsSerializer.Meta):
        fields = [*WarriorSkillsSerializer.Meta.fields, "profession_id"]

    def validate_skills(self, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if any("skill" not in item or "level" not in item for item in items):
            raise serializers.ValidationError("Укажите навык и его уровень.")
        if len({item["skill"].pk for item in items}) != len(items):
            raise serializers.ValidationError("Один навык указан дважды.")
        return items

    def replace_skills(self, warrior: Warrior, items: list[dict[str, Any]]) -> None:
        warrior.abilities.all().delete()
        for item in items:
            SkillOfWarrior.objects.create(warrior=warrior, **item)

    @transaction.atomic
    def create(self, validated_data: dict[str, Any]) -> Warrior:
        abilities = validated_data.pop("abilities", [])
        warrior = super().create(validated_data)
        self.replace_skills(warrior, abilities)
        return warrior

    @transaction.atomic
    def update(self, instance: Warrior, validated_data: dict[str, Any]) -> Warrior:
        abilities = validated_data.pop("abilities", None)
        warrior = super().update(instance, validated_data)
        if abilities is not None:
            self.replace_skills(warrior, abilities)
        return warrior
