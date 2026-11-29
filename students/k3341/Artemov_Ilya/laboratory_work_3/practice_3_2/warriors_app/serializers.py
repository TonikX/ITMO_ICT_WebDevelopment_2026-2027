from django.db import transaction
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


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ("id", "race", "name", "level")


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = (*WarriorSerializer.Meta.fields, "profession")


class WarriorSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("skill", "level")


class WarriorSkillsSerializer(WarriorSerializer):
    skills = WarriorSkillSerializer(source="skill_links", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = (*WarriorSerializer.Meta.fields, "skills")


class WarriorSkillInputSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillOfWarrior
        fields = ("skill", "level")

    def validate(self, attrs):
        missing = set(self.Meta.fields) - attrs.keys()
        if missing:
            raise serializers.ValidationError({field: "Обязательное поле." for field in sorted(missing)})
        return attrs


class WarriorDetailSerializer(WarriorSkillsSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession", queryset=Profession.objects.all(),
        write_only=True, required=False, allow_null=True,
    )
    skill_levels = WarriorSkillInputSerializer(many=True, write_only=True, required=False)

    class Meta(WarriorSkillsSerializer.Meta):
        fields = (*WarriorSkillsSerializer.Meta.fields, "profession", "profession_id", "skill_levels")

    def validate_skill_levels(self, skills):
        skill_ids = [entry["skill"].pk for entry in skills]
        if len(skill_ids) != len(set(skill_ids)):
            raise serializers.ValidationError("Укажите каждое умение не более одного раза.")
        return skills

    @transaction.atomic
    def update(self, instance, validated_data):
        skill_levels = validated_data.pop("skill_levels", None)
        instance = super().update(instance, validated_data)
        if skill_levels is not None:
            instance.skill_links.all().delete()
            SkillOfWarrior.objects.bulk_create([
                SkillOfWarrior(warrior=instance, **entry) for entry in skill_levels
            ])
        return instance
