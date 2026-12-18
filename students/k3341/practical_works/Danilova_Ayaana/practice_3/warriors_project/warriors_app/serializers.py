from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class ProfessionCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)
    description = serializers.CharField()

    def create(self, validated_data):
        return Profession.objects.create(**validated_data)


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
        fields = ("id", "name", "race", "level", "profession", "skill")


class WarriorSkillSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="skill_id", read_only=True)
    title = serializers.CharField(source="skill.title", read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("id", "title", "level")


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorSkillsSerializer(WarriorSerializer):
    skill = WarriorSkillSerializer(
        source="skillofwarrior_set", many=True, read_only=True,
    )


class WarriorDetailSerializer(WarriorSkillsSerializer):
    profession = ProfessionSerializer(read_only=True)


class WarriorUpdateSerializer(WarriorSerializer):
    class Meta(WarriorSerializer.Meta):
        fields = ("id", "name", "race", "level", "profession")
