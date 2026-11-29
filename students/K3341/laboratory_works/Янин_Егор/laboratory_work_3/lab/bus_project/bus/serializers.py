from rest_framework import serializers
from .models import Bus
import re


class BusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bus
        fields = '__all__'

    def validate_registration_number(self, value):
        if not value:
            raise serializers.ValidationError("Registration number is required.")
        pattern = r'^[АВЕКМНОРСТУХABEKMHOPCTYX]\d{3}[АВЕКМНОРСТУХABEKMHOPCTYX]{2}\s?\d{2,3}$'
        if not re.fullmatch(pattern, value):
            raise serializers.ValidationError("Invalid registration number format.")
        return value

    def create(self, validated_data):
        return Bus.objects.create(**validated_data)

    def destroy(self, instance):
        instance.is_active = False
        instance.save()