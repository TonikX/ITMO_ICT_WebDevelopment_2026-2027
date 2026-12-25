from rest_framework import serializers
from .models import Skill, Profession, Warrior, SkillOfWarrior

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'

class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = '__all__'

class SkillOfWarriorSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)
    class Meta:
        model = SkillOfWarrior
        fields = ['skill', 'level']

class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    class Meta:
        model = Warrior
        fields = ['id','name','race','level','profession']

class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = SkillOfWarriorSerializer(source='assignments', many=True, read_only=True)
    class Meta:
        model = Warrior
        fields = ['id','name','race','level','skills']

class WarriorDetailSerializer(WarriorProfessionSerializer):
    skills = SkillOfWarriorSerializer(source='assignments', many=True, read_only=True)
    class Meta(WarriorProfessionSerializer.Meta):
        fields = ['id','name','race','level','profession','skills']

class WarriorWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ['id','name','race','level','profession']

class AssignmentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillOfWarrior
        fields = '__all__'
