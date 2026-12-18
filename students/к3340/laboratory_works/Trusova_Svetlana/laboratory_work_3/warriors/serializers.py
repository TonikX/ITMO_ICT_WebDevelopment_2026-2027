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


class MasterySerializer(serializers.Serializer):
    skill = SkillSerializer(read_only=True)
    skill_id = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(), source="skill", write_only=True)
    level = serializers.IntegerField(min_value=0, max_value=2147483647)


class ByProfession(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession")


class BySkill(serializers.ModelSerializer):
    skills = MasterySerializer(many=True, source="masteries", read_only=True)

    class Meta:
        model = Warrior
        fields = ("id", "name", "race", "level", "profession", "skills")


class WarriorSerializer(ByProfession):
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession", queryset=Profession.objects.all(),
        allow_null=True, required=False, write_only=True)
    skills = MasterySerializer(many=True, source="masteries", required=False)

    class Meta(ByProfession.Meta):
        fields = ByProfession.Meta.fields + ("profession_id", "skills")

    def validate_skills(self, items):
        if any("skill" not in item or "level" not in item for item in items):
            raise serializers.ValidationError("Укажите skill_id и level.")
        if len({item["skill"].pk for item in items}) != len(items):
            raise serializers.ValidationError("Навык указан дважды.")
        return items

    @staticmethod
    def replace_skills(warrior, items):
        warrior.masteries.all().delete()
        SkillOfWarrior.objects.bulk_create([
            SkillOfWarrior(warrior=warrior, **item) for item in items])

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("masteries", [])
        warrior = super().create(validated_data)
        self.replace_skills(warrior, items)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        items = validated_data.pop("masteries", None)
        warrior = super().update(instance, validated_data)
        if items is not None:
            self.replace_skills(warrior, items)
        return warrior

