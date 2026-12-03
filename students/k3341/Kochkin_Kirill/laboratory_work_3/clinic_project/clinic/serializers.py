from djoser.serializers import UserSerializer
from rest_framework import serializers
from .models import (
    Patient, MedicalCard, Specialty, Doctor, Cabinet,
    DoctorSchedule, Appointment, Service,
    AppointmentService, Payment
)


class CurrentUserSerializer(UserSerializer):
    is_staff = serializers.BooleanField(read_only=True)

    class Meta(UserSerializer.Meta):
        fields = (*UserSerializer.Meta.fields, 'is_staff')
        read_only_fields = ('is_staff',)


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'


class MedicalCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalCard
        fields = '__all__'


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = '__all__'


class DoctorScheduleSerializer(serializers.ModelSerializer):
    doctor_name = serializers.StringRelatedField(source='doctor', read_only=True)
    specialty_name = serializers.StringRelatedField(source='doctor.specialty', read_only=True)

    def validate(self, attrs):
        def value(field):
            return attrs.get(field, getattr(self.instance, field, None))

        if not value('is_working_day'):
            return attrs

        start, end = value('start_time'), value('end_time')
        if not start or not end or start >= end:
            raise serializers.ValidationError({
                'end_time': 'Укажите начало и окончание рабочей смены.',
            })

        break_start, break_end = value('break_start'), value('break_end')
        if not break_start or not break_end or not start <= break_start < break_end <= end:
            raise serializers.ValidationError({
                'break_end': 'Укажите начало и окончание обеда в пределах рабочей смены.',
            })
        return attrs

    class Meta:
        model = DoctorSchedule
        fields = '__all__'


class DoctorSerializer(serializers.ModelSerializer):
    schedules = DoctorScheduleSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Doctor
        fields = '__all__'


class CabinetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cabinet
        fields = '__all__'


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'


class AppointmentServiceSerializer(serializers.ModelSerializer):
    service_info = ServiceSerializer(
        source='service',
        read_only=True
    )

    class Meta:
        model = AppointmentService
        fields = '__all__'


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.StringRelatedField(source='medical_card.patient', read_only=True)
    doctor_name = serializers.StringRelatedField(source='doctor', read_only=True)
    cabinet_number = serializers.CharField(source='cabinet.number', read_only=True)
    is_paid = serializers.SerializerMethodField()
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    appointment_services = AppointmentServiceSerializer(
        many=True,
        read_only=True
    )

    services_detail = ServiceSerializer(
        source='services',
        many=True,
        read_only=True
    )

    def get_is_paid(self, appointment):
        return getattr(appointment, 'payment', None) is not None

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        if validated_data:
            instance.save(update_fields=validated_data.keys())
        instance.refresh_from_db(fields=['status'])
        return instance

    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ('status',)


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'