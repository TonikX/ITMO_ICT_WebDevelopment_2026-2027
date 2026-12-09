from rest_framework import serializers

from .models import Warrior


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "name", "race"]
