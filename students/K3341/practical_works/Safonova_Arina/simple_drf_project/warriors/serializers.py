from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = '__all__'


class AbilitySerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='skill.title', read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ['warrior', 'skill', 'title', 'level']


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'profession']


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(WarriorSerializer):
    skills = AbilitySerializer(source='abilities', many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = WarriorSerializer.Meta.fields + ['skills']


class WarriorDetailSerializer(WarriorSkillsSerializer):
    profession = ProfessionSerializer(read_only=True)
