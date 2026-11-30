from rest_framework import serializers
from .models import Warrior, Profession, Skill, SkillOfWarrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = '__all__'


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = '__all__'


class WarriorProfessionSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta:
        model = Warrior
        fields = '__all__'


class WarriorSkillsSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = '__all__'


class WarriorDetailSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer(read_only=True)
    skills = SkillSerializer(many=True, read_only=True)

    class Meta:
        model = Warrior
        fields = '__all__'


class WarriorUpdateSerializer(serializers.ModelSerializer):
    skills = serializers.PrimaryKeyRelatedField(
        queryset=Skill.objects.all(),
        many=True,
        required=False
    )

    class Meta:
        model = Warrior
        fields = ['race', 'name', 'level', 'profession', 'skills']

    def update(self, instance, validated_data):
        skills = validated_data.pop('skills', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if skills is not None:
            SkillOfWarrior.objects.filter(warrior=instance).delete()

            for skill in skills:
                SkillOfWarrior.objects.create(
                    warrior=instance,
                    skill=skill,
                    level=1
                )

        return instance