from django.db import transaction
from rest_framework import serializers
from .models import *


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = "__all__"


class ProfessionCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)
    description = serializers.CharField()

    def create(self, validated_data):
        profession = Profession(**validated_data)
        profession.save()
        return Profession(**validated_data)


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["title", "description"]


class SkillRelatedSerializer(serializers.ModelSerializer):
    warrior_skils = WarriorSerializer(many=True)

    class Meta:
        model = Skill
        fields = ["title", "warrior_skils"]


class WarriorRelatedSerializer(serializers.ModelSerializer):
    skill = serializers.SlugRelatedField(read_only=True, many=True,
                                          slug_field='title')

    class Meta:
        model = Warrior
        fields = "__all__"


class WarriorDepthSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = "__all__"

        depth = 1


class WarriorNestedSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()
    skill = SkillSerializer(many=True)

    race = serializers.CharField(source="get_race_display", read_only=True)

    class Meta:
        model = Warrior
        fields = "__all__"


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillSerializer(serializers.ModelSerializer):
    id = serializers.PrimaryKeyRelatedField(source="skill", queryset=Skill.objects.all())
    title = serializers.CharField(source="skill.title", read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ["id", "title", "level"]


class WarriorWithSkillsSerializer(WarriorSerializer):
    skill = WarriorSkillSerializer(source="skillofwarrior_set", many=True, read_only=True)


class WarriorDetailSerializer(WarriorNestedSerializer):
    skill = WarriorSkillSerializer(source="skillofwarrior_set", many=True, read_only=True)


class WarriorWriteSerializer(serializers.ModelSerializer):
    skill = WarriorSkillSerializer(source="skillofwarrior_set", many=True, required=False)

    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level", "profession", "skill"]

    def validate_skill(self, skills):
        for item in skills:
            if "skill" not in item or "level" not in item:
                raise serializers.ValidationError("Укажи id и level каждого навыка.")
        ids = [item["skill"].pk for item in skills]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError("Один навык указан несколько раз.")
        return skills

    def save_skills(self, warrior, skills):
        for item in skills:
            SkillOfWarrior.objects.create(warrior=warrior, **item)

    @transaction.atomic
    def create(self, validated_data):
        skills = validated_data.pop("skillofwarrior_set", [])
        warrior = super().create(validated_data)
        self.save_skills(warrior, skills)
        return warrior

    @transaction.atomic
    def update(self, instance, validated_data):
        skills = validated_data.pop("skillofwarrior_set", None)
        warrior = super().update(instance, validated_data)
        if skills is not None:
            warrior.skillofwarrior_set.all().delete()
            self.save_skills(warrior, skills)
        return warrior
