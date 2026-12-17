from rest_framework import serializers

from .models import Profession, Skill, Warrior, WarriorSkill


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ['id', 'title']


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'title']


class WarriorSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = WarriorSkill
        fields = ['skill', 'level']


class WarriorSerializer(serializers.ModelSerializer):
    profession_info = ProfessionSerializer(source='profession', read_only=True)
    skill_links = WarriorSkillSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'profession', 'profession_info', 'skill_links']

    def validate_level(self, value):
        if value > 100:
            raise serializers.ValidationError('Уровень не может быть больше 100.')
        return value


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'profession']


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skill_links = WarriorSkillSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'skill_links']
