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


class LearnedSkillSerializer(serializers.ModelSerializer):
    id = serializers.PrimaryKeyRelatedField(source="skill", queryset=Skill.objects.all())
    title = serializers.CharField(source="skill.title", read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["id", "title", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    race_name = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "race_name", "level"]


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "profession", "skills"]
        read_only_fields = ["skills"]


class WarriorSkillsSerializer(WarriorSerializer):
    skills = LearnedSkillSerializer(source="skill_links", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "profession", "skills"]


class WarriorDetailSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession", queryset=Profession.objects.all(), write_only=True,
        allow_null=True, required=False,
    )
    skills = LearnedSkillSerializer(source="skill_links", many=True, required=False)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "profession", "profession_id", "skills"]

    def validate_skills(self, skills):
        ids = set()
        for entry in skills:
            # При PATCH DRF разрешает пропуск полей и у вложенных объектов.
            if "skill" not in entry or "level" not in entry:
                raise serializers.ValidationError("Для каждого умения укажите id и level.")
            skill_id = entry["skill"].pk
            if skill_id in ids:
                raise serializers.ValidationError("Умение можно указать только один раз.")
            ids.add(skill_id)
        return skills

    def add_skills(self, warrior, skills):
        SkillOfWarrior.objects.bulk_create(
            [SkillOfWarrior(warrior=warrior, **entry) for entry in skills]
        )

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("skill_links", [])
        warrior = super().create(validated_data)
        self.add_skills(warrior, skills)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("skill_links", None)
        warrior = super().update(instance, validated_data)
        if skills is not None:
            warrior.skill_links.all().delete()
            self.add_skills(warrior, skills)
        return warrior
