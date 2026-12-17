from django.db.models import Q
from rest_framework import serializers
from .models import *
import re


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'phone', 'role')


class DjoserUserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'phone', 'role')


class BusTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusType
        fields = '__all__'


class DriverClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverClass
        fields = '__all__'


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


class BusLineStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusLineStatus
        fields = '__all__'


class ReportBusSerializer(serializers.ModelSerializer):
    bus_type = BusTypeSerializer(read_only=True)

    class Meta:
        model = Bus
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
    routes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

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
    routes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Driver
        fields = '__all__'


class ReportDriverSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    driver_class = DriverClassSerializer(read_only=True)
    routes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Driver
        fields = '__all__'


class WorkScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkSchedule
        fields = '__all__'

    def validate(self, attrs):
        driver = attrs.get('driver', getattr(self.instance, 'driver', None))
        route = attrs.get('route', getattr(self.instance, 'route', None))
        bus = attrs.get('bus', getattr(self.instance, 'bus', None))
        work_date = attrs.get('work_date', getattr(self.instance, 'work_date', None))
        shift_start = attrs.get('shift_start', getattr(self.instance, 'shift_start', None))
        shift_end = attrs.get('shift_end', getattr(self.instance, 'shift_end', None))

        if driver is not None and not driver.is_active:
            raise serializers.ValidationError({'driver': 'Driver must be active.'})
        if bus is not None and not bus.is_active:
            raise serializers.ValidationError({'bus': 'Bus must be active.'})
        if route is not None and not route.is_active:
            raise serializers.ValidationError({'route': 'Route must be active.'})

        if shift_start is not None and shift_end is not None:
            if shift_start >= shift_end:
                raise serializers.ValidationError({'shift_end': 'Shift end must be after shift start.'})

        if all(value is not None for value in 
               (driver, bus, work_date, shift_start, shift_end)):
            conflicting = WorkSchedule.objects.filter(
                work_date=work_date,
                shift_start__lt=shift_end,
                shift_end__gt=shift_start,
            ).filter(Q(driver=driver) | Q(bus=bus))

            if self.instance is not None:
                conflicting = conflicting.exclude(pk=self.instance.pk)

            if conflicting.exists():
                raise serializers.ValidationError(
                    'Driver or bus is already assigned to an overlapping shift.'
                )

        return attrs


class SoftDeleteSerializer(serializers.Serializer):
    is_active = serializers.BooleanField(read_only=True)

    def update(self, instance, validated_data):
        instance.is_active = False
        instance.save(update_fields=('is_active',))
        return instance


class RouteWorkScheduleReportSerializer(serializers.ModelSerializer):
    bus = ReportBusSerializer(read_only=True)

    class Meta:
        model = WorkSchedule
        fields = ('work_date', 'shift_start', 'shift_end', 'bus', 'note')


class RouteDriverReportSerializer(serializers.ModelSerializer):
    routes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Driver
        fields = (
            'id',
            'name',
            'surname',
            'patronymic',
            'phone',
            'driver_class',
            'routes',
            'schedules',
        )

    driver_class = DriverClassSerializer(read_only=True)
    schedules = RouteWorkScheduleReportSerializer(
        source='report_schedules',
        many=True,
        read_only=True,
    )


class RouteDriversReportSerializer(serializers.Serializer):
    route = AllRouteSerializer(read_only=True)
    drivers = RouteDriverReportSerializer(many=True, read_only=True)


class RouteMovementReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = ('id', 'route_number', 'movement_start', 'movement_end')


class DriversByClassReportSerializer(serializers.ModelSerializer):
    active_driver_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = DriverClass
        fields = ('id', 'name', 'active_driver_count')


class FleetRouteReportSerializer(serializers.ModelSerializer):
    buses = ReportBusSerializer(many=True, read_only=True)
    drivers = ReportDriverSerializer(many=True, read_only=True)

    class Meta:
        model = Route
        fields = '__all__'


class FleetBusTypeReportSerializer(serializers.ModelSerializer):
    routes = FleetRouteReportSerializer(many=True, read_only=True)

    class Meta:
        model = BusType
        fields = ('id', 'type_name', 'capacity', 'routes')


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