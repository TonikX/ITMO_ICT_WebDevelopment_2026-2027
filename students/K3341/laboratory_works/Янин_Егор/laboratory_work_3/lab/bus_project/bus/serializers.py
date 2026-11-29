from rest_framework import serializers
from .models import Bus, BusType, Driver, DriverClass, Route, SalaryRate
import re


class BusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bus
        exclude = ('is_active',)

    def validate_registration_number(self, value):
        if not value:
            raise serializers.ValidationError("Registration number is required.")
        pattern = r'^[АВЕКМНОРСТУХABEKMHOPCTYX]\d{3}[АВЕКМНОРСТУХABEKMHOPCTYX]{2}\s?\d{2,3}$'
        if not re.fullmatch(pattern, value):
            raise serializers.ValidationError("Invalid registration number format.")
        return value

    def create(self, validated_data):
        return Bus.objects.create(**validated_data)


class AllBusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bus
        fields = '__all__'


class BusTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusType
        fields = '__all__'


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        exclude = ('is_active',)


class AllRouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = '__all__'


class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        exclude = ('is_active',)

    def validate_passport_series(self, value):
        if not value:
            raise serializers.ValidationError("Passport series is required.")
        pattern = r'^\d{4}$'
        if not re.fullmatch(pattern, value):
            raise serializers.ValidationError("Invalid passport series format.")
        return value

    def validate_passport_number(self, value):
        if not value:
            raise serializers.ValidationError("Passport number is required.")
        pattern = r'^\d{6}$'
        if not re.fullmatch(pattern, value):
            raise serializers.ValidationError("Invalid passport number format.")
        return value

    def validate_phone(self, value):
        if not value:
            raise serializers.ValidationError("Phone number is required.")
        pattern = r'^\+?\d{10,15}$'
        if not re.fullmatch(pattern, value):
            raise serializers.ValidationError("Invalid phone number format.")
        return value

    def validate(self, attrs):
        birth_date = attrs.get(
            'birth_date',
            getattr(self.instance, 'birth_date', None)
        )
        hire_date = attrs.get(
            'hire_date',
            getattr(self.instance, 'hire_date', None)
        )
        if birth_date is not None and hire_date is not None and birth_date >= hire_date:
            raise serializers.ValidationError("Hire date must be after birth date.")
        return attrs

    def create(self, validated_data):
        return Driver.objects.create(**validated_data)


class AllDriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = '__all__'


class SoftDeleteSerializer(serializers.Serializer):
    is_active = serializers.BooleanField(read_only=True)

    def update(self, instance, validated_data):
        instance.is_active = False
        instance.save(update_fields=('is_active',))
        return instance


class DriverClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverClass
        fields = '__all__'


class SalaryRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryRate
        fields = '__all__'

    def validate(self, attrs):
        experience_from = attrs.get(
            'experience_from',
            getattr(self.instance, 'experience_from', None),
        )
        experience_to = attrs.get(
            'experience_to',
            getattr(self.instance, 'experience_to', None),
        )

        if (experience_from is not None and experience_to is not None
            and experience_from > experience_to):
            raise serializers.ValidationError('experience_from must not exceed experience_to.')

        return attrs