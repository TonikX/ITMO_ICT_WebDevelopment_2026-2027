from datetime import date
from django.utils import timezone
from rest_framework import serializers
from . import models


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.User
        fields = ("id", "username", "email", "phone", "role", "is_superuser")
        read_only_fields = ("username", "role", "is_superuser")


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Department
        fields = "__all__"


class CabinetSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Cabinet
        fields = "__all__"


class ServiceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = models.ServiceCategory
        fields = "__all__"


class MedicalServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.MedicalService
        fields = "__all__"


class DiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Diagnosis
        fields = "__all__"

    def validate_icd10_code(self, code):
        if self.instance and code != self.instance.pk:
            raise serializers.ValidationError("Код диагноза нельзя менять.")
        return code


class ContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.EmploymentContract
        fields = "__all__"

    def validate(self, attrs):
        # При PATCH клиент передаёт только изменённые поля.
        contract = self.instance
        start = attrs.get("starts_on") or contract.starts_on
        end = attrs.get("ends_on", contract.ends_on if contract else None) or date.max
        doctor = attrs.get("doctor") or contract.doctor
        if start > end:
            raise serializers.ValidationError("Проверьте даты договора.")
        # Два договора на одного врача не должны пройти проверку одновременно.
        models.Doctor.objects.select_for_update().get(pk=doctor.pk)
        others = doctor.contracts.filter(starts_on__lte=end).exclude(ends_on__lt=start)
        if self.instance:
            others = others.exclude(pk=self.instance.pk)
            visits = self.instance.appointments
            if visits.exists() and (
                doctor != self.instance.doctor
                or attrs.get("specialty", contract.specialty) != contract.specialty
                or visits.exclude(visited_at__date__range=(start, end)).exists()
            ):
                raise serializers.ValidationError("Изменение нарушит историю приёмов.")
        if others.exists():
            raise serializers.ValidationError("Договоры врача пересекаются.")
        return attrs


class ScheduleSerializer(serializers.ModelSerializer):
    weekday = serializers.IntegerField(min_value=1, max_value=7)

    class Meta:
        model = models.DoctorSchedule
        fields = ("doctor", "weekday", "starts_at", "ends_at")
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=models.DoctorSchedule.objects.all(),
                fields=("doctor", "weekday"),
            )
        ]

    def validate(self, attrs):
        schedule = self.instance
        doctor = attrs.get("doctor") or schedule.doctor
        weekday = attrs.get("weekday") or schedule.weekday
        if schedule and (doctor.pk, weekday) != schedule.pk:
            raise serializers.ValidationError(
                "Для переноса удалите день и добавьте новый."
            )
        start = attrs.get("starts_at") or schedule.starts_at
        end = attrs.get("ends_at") or schedule.ends_at
        if start >= end:
            raise serializers.ValidationError("Проверьте часы работы.")
        return attrs


class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = models.Patient
        fields = "__all__"


class DoctorSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = models.Doctor
        fields = "__all__"


class DoctorDetailSerializer(DoctorSerializer):
    contracts = ContractSerializer(many=True, read_only=True)
    schedules = ScheduleSerializer(many=True, read_only=True)
    patients = serializers.SerializerMethodField()

    def get_patients(self, doctor):
        patients = models.Patient.objects.filter(
            appointments__contract__doctor=doctor
        ).distinct()
        return PatientSerializer(patients, many=True).data


class SpecialtySerializer(serializers.ModelSerializer):
    contracts = ContractSerializer(many=True, read_only=True)

    class Meta:
        model = models.Specialization
        fields = "__all__"


class PaymentSerializer(serializers.ModelSerializer):
    expected_total = serializers.DecimalField(
        max_digits=30, decimal_places=2, write_only=True, required=False
    )

    class Meta:
        model = models.Payment
        fields = ("appointment", "method", "paid_at", "expected_total")

    def validate(self, attrs):
        visit = models.Appointment.objects.select_for_update().get(
            pk=attrs["appointment"].pk
        )
        expected = attrs.pop("expected_total", None)
        if expected is not None and visit.total_cost != expected:
            raise serializers.ValidationError(
                "Сумма изменилась. Обновите журнал и проверьте услуги."
            )
        paid = attrs.setdefault("paid_at", timezone.now())
        if paid < visit.visited_at or paid > timezone.now():
            raise serializers.ValidationError("Проверьте время оплаты.")
        if hasattr(visit, "payment") or not visit.appointment_services.exists():
            raise serializers.ValidationError("Нет услуг к оплате.")
        return attrs


class LineSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.AppointmentService
        fields = ("service", "quantity", "unit_price")
        read_only_fields = ("unit_price",)


class VisitSerializer(serializers.ModelSerializer):
    # Журнал и история пациента не требуют загрузки всех справочников.
    patient_name = serializers.ReadOnlyField(source="patient.full_name")
    card_number = serializers.ReadOnlyField(source="patient.card_number")
    doctor_id = serializers.ReadOnlyField(source="contract.doctor_id")
    doctor_name = serializers.ReadOnlyField(source="contract.doctor.full_name")
    cabinet_number = serializers.ReadOnlyField(source="cabinet.number")
    diagnosis_name = serializers.StringRelatedField(source="diagnosis")
    appointment_services = LineSerializer(many=True, allow_empty=False)
    payment = PaymentSerializer(read_only=True)
    total_cost = serializers.DecimalField(
        max_digits=30, decimal_places=2, read_only=True
    )

    class Meta:
        model = models.Appointment
        exclude = ("services",)

    def validate(self, attrs):
        if self.instance and hasattr(self.instance, "payment"):
            raise serializers.ValidationError("Приём уже оплачен.")
        contract = attrs.get("contract") or self.instance.contract
        contract = models.EmploymentContract.objects.select_for_update().get(
            pk=contract.pk
        )
        visit = attrs.get("visited_at") or self.instance.visited_at
        day = timezone.localdate(visit)
        if visit > timezone.now() or not contract.starts_on <= day <= (
            contract.ends_on or date.max
        ):
            raise serializers.ValidationError(
                "Приём должен состояться в период действия договора."
            )
        lines = attrs.get("appointment_services", [])
        seen = set()
        existing = {}
        if self.instance:
            for line in self.instance.appointment_services.all():
                existing[line.service_id] = line.unit_price
        for line in lines:
            service = line.get("service")
            if not service or service.pk in seen:
                raise serializers.ValidationError("Выберите услугу без повторов.")
            seen.add(service.pk)
            if service.pk not in existing and not service.is_active:
                raise serializers.ValidationError("Услуга в архиве.")
            line["unit_price"] = existing.get(service.pk, service.current_price)
        return attrs

    def create(self, data):
        lines = data.pop("appointment_services")
        visit = super().create(data)
        for line in lines:
            visit.appointment_services.create(**line)
        return visit

    def update(self, instance, data):
        lines = data.pop("appointment_services", None)
        if lines is not None:
            instance.appointment_services.all().delete()
            for line in lines:
                instance.appointment_services.create(**line)
        return super().update(instance, data)
