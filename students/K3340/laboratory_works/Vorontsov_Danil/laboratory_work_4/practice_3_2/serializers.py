from rest_framework import serializers

from .models import Profession, Skill, Warrior, WarriorSkill


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ["id", "title", "description"]


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ["id", "title", "description"]


class SkillLevelSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = WarriorSkill
        fields = ["skill", "level"]


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "name", "race", "level"]


class WarriorProfessionSerializer(WarriorSerializer):
    profession = ProfessionSerializer(read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "profession"]


class WarriorSkillsSerializer(WarriorSerializer):
    skills = SkillLevelSerializer(source="skill_levels", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "skills"]


class WarriorDetailSerializer(WarriorProfessionSerializer):
    skills = SkillLevelSerializer(source="skill_levels", many=True, read_only=True)

    class Meta(WarriorProfessionSerializer.Meta):
        fields = [*WarriorProfessionSerializer.Meta.fields, "skills"]


class SkillLevelInput(serializers.Serializer):
    skill = serializers.PrimaryKeyRelatedField(queryset=Skill.objects.all())
    level = serializers.IntegerField(min_value=0, max_value=32767)


class WarriorWriteSerializer(WarriorSerializer):
    skills = SkillLevelInput(many=True, required=False, write_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "profession", "skills"]

    def validate_skills(self, skills):
        if len({item["skill"].pk for item in skills}) != len(skills):
            raise serializers.ValidationError("Умение можно указать один раз.")
        return skills

    def create(self, validated_data):
        skills = validated_data.pop("skills", [])
        warrior = super().create(validated_data)
        self.save_skills(warrior, skills)
        return warrior

    def update(self, instance, validated_data):
        skills = validated_data.pop("skills", None)
        warrior = super().update(instance, validated_data)
        if skills is not None:
            warrior.skill_levels.all().delete()
            self.save_skills(warrior, skills)
        return warrior

    @staticmethod
    def save_skills(warrior, skills):
        WarriorSkill.objects.bulk_create([WarriorSkill(warrior=warrior, **item) for item in skills])

    def to_representation(self, instance):
        return WarriorDetailSerializer(instance, context=self.context).data
