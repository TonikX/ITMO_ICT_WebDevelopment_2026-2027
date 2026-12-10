from django.db import transaction
from rest_framework import serializers
from .models import Profession, Skill, Warrior, SkillOfWarrior


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "title", "description"]


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "title"]


class AbilityReadSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["skill", "level"]


class AbilityWriteSerializer(serializers.Serializer):
    skill = serializers.PrimaryKeyRelatedField(queryset=Skill.objects.all())
    level = serializers.IntegerField(min_value=0)


class WarriorSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession",
        queryset=Profession.objects.all(),
        allow_null=True,
        required=False,
        write_only=True,
    )
    skills = AbilityReadSerializer(source="abilities", many=True, read_only=True)
    skill_links = AbilityWriteSerializer(many=True, write_only=True, required=False)
    race_display = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = [
            "id",
            "name",
            "race",
            "race_display",
            "level",
            "profession",
            "profession_id",
            "skills",
            "skill_links",
        ]

    def validate_skill_links(self, value):
        ids = [item["skill"].pk for item in value]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError("Навык нельзя повторять в одном списке.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        abilities = validated_data.pop("skill_links", [])
        warrior = super().create(validated_data)
        for ability in abilities:
            SkillOfWarrior.objects.create(warrior=warrior, **ability)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        abilities = validated_data.pop("skill_links", None)
        instance = super().update(instance, validated_data)
        if abilities is not None:
            instance.abilities.all().delete()
            for ability in abilities:
                SkillOfWarrior.objects.create(warrior=instance, **ability)
        return instance


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession"]


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = AbilityReadSerializer(source="abilities", many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "skills"]
