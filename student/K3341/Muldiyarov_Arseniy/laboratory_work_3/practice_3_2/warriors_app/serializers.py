from rest_framework import serializers
from .models import Profession, Skill, Warrior, SkillOfWarrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'title']


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ['id', 'title', 'description']


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ['id', 'race', 'name', 'level', 'profession']


class SkillLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillOfWarrior
        fields = ['id', 'warrior', 'skill', 'level']


class NestedSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ['skill', 'level']


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = NestedSkillSerializer(source='skill_links', many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'skills']


class WarriorDetailSerializer(WarriorProfessionSerializer):
    skills = NestedSkillSerializer(source='skill_links', many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = WarriorSerializer.Meta.fields + ['skills']
