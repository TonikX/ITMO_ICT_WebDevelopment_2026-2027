from rest_framework import serializers
from .models import Warrior, Profession, Skill, SkillOfWarrior


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = '__all__'


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'


class SkillOfWarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillOfWarrior
        fields = '__all__'
        validators = [serializers.UniqueTogetherValidator(queryset=SkillOfWarrior.objects.all(), fields=('skill', 'warrior'))]


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = '__all__'
        read_only_fields = ('skill',)


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = ('id', 'race', 'name', 'level', 'profession')


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ('id', 'race', 'name', 'level', 'skill')


class WarriorNestedSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)
    skill = SkillSerializer(many=True, read_only=True)
    warrior_skills = SkillOfWarriorSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = ('id', 'race', 'name', 'level', 'profession', 'skill', 'warrior_skills')
