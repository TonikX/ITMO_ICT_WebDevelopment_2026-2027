from collections import defaultdict
from decimal import Decimal
from django.db import transaction
from django.db.models import Count, F, ProtectedError, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import filters, permissions, serializers, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from . import models, serializers as clinic_serializers


class ClinicAccess(permissions.BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return user.is_authenticated and (
            user.is_superuser or user.role in ("admin", "staff")
        )


class ClinicViewSet(viewsets.ModelViewSet):
    permission_classes = [ClinicAccess]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError("Запись используется и не может быть удалена.")


class TransactionalViewSet(ClinicViewSet):
    """Договор, приём и оплата проверяются и сохраняются в одной транзакции."""

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action in ("update", "partial_update"):
            return queryset.select_for_update()
        return queryset

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)


class DepartmentViewSet(ClinicViewSet):
    queryset = models.Department.objects.all()
    serializer_class = clinic_serializers.DepartmentSerializer


class CabinetViewSet(ClinicViewSet):
    queryset = models.Cabinet.objects.all()
    serializer_class = clinic_serializers.CabinetSerializer


class MedicalServiceViewSet(ClinicViewSet):
    queryset = models.MedicalService.objects.all()
    serializer_class = clinic_serializers.MedicalServiceSerializer


class ServiceCategoryViewSet(ClinicViewSet):
    queryset = models.ServiceCategory.objects.all()
    serializer_class = clinic_serializers.ServiceCategorySerializer


class DiagnosisViewSet(ClinicViewSet):
    queryset = models.Diagnosis.objects.all()
    serializer_class = clinic_serializers.DiagnosisSerializer
    # Код МКБ-10 может содержать точку.
    lookup_value_regex = "[^/]+"


class SpecializationViewSet(ClinicViewSet):
    queryset = models.Specialization.objects.prefetch_related("contracts")
    serializer_class = clinic_serializers.SpecialtySerializer


class PatientViewSet(ClinicViewSet):
    queryset = models.Patient.objects.all()
    serializer_class = clinic_serializers.PatientSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["last_name", "first_name", "middle_name", "card_number"]


class DoctorViewSet(ClinicViewSet):
    queryset = models.Doctor.objects.all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            return clinic_serializers.DoctorDetailSerializer
        return clinic_serializers.DoctorSerializer


class EmploymentContractViewSet(TransactionalViewSet):
    queryset = models.EmploymentContract.objects.all()
    serializer_class = clinic_serializers.ContractSerializer


class DoctorScheduleViewSet(ClinicViewSet):
    queryset = models.DoctorSchedule.objects.all()
    serializer_class = clinic_serializers.ScheduleSerializer
    lookup_value_regex = r"[0-9]+-[1-7]"

    def get_object(self):
        # В URL пара ключей передаётся как «номер врача-день недели».
        doctor, weekday = self.kwargs["pk"].split("-")
        self.kwargs["pk"] = (int(doctor), int(weekday))
        return super().get_object()


class PaymentViewSet(TransactionalViewSet):
    queryset = models.Payment.objects.all()
    serializer_class = clinic_serializers.PaymentSerializer
    http_method_names = ["get", "post", "head", "options"]


class VisitFilters(serializers.Serializer):
    doctor = serializers.IntegerField(required=False)
    patient = serializers.IntegerField(required=False)
    date = serializers.DateField(required=False)
    paid = serializers.BooleanField(required=False)


class AppointmentViewSet(TransactionalViewSet):
    queryset = models.Appointment.objects.prefetch_related(
        "appointment_services", "payment"
    )
    serializer_class = clinic_serializers.VisitSerializer

    def get_queryset(self):
        visits = super().get_queryset()
        if self.action != "list":
            return visits

        visits = visits.select_related("patient", "contract__doctor", "cabinet", "diagnosis")
        params = VisitFilters(data=self.request.query_params.dict())
        params.is_valid(raise_exception=True)
        values = params.validated_data
        if "doctor" in values:
            visits = visits.filter(contract__doctor_id=values["doctor"])
        if "patient" in values:
            visits = visits.filter(patient_id=values["patient"])
        if "date" in values:
            visits = visits.filter(visited_at__date=values["date"])
        if "paid" in values:
            visits = visits.filter(payment__isnull=not values["paid"])
        return visits


class Analytics(APIView):
    permission_classes = [ClinicAccess]

    def visits(self):
        return models.Appointment.objects.select_related(
            "patient", "contract__doctor", "diagnosis", "payment"
        ).prefetch_related("appointment_services")

    def row(self, v):
        return dict(
            patient_name=v.patient.full_name,
            card=v.patient.card_number,
            visited_at=v.visited_at,
            diagnosis=str(v.diagnosis),
            doctor=v.contract.doctor.full_name,
            total_cost=v.total_cost,
            paid=hasattr(v, "payment"),
        )


class DoctorAlphabeticalPatientsView(Analytics):
    def get(self, request, doctor_id):
        visits = (
            self.visits()
            .filter(contract__doctor_id=doctor_id)
            .order_by("patient", "visited_at")
        )
        return Response({"results": [self.row(v) for v in visits]})


class ENTPatientsBirthAfter1987View(Analytics):
    def get(self, request):
        patients = models.Patient.objects.filter(
            birth_date__year__gt=1987,
            appointments__contract__specialty__name__iexact="Отоларинголог",
        ).distinct()
        return Response(
            {
                "results": [
                    dict(patient_name=p.full_name, phone=p.phone) for p in patients
                ]
            }
        )


class DoctorsWorkingOnDayView(Analytics):
    def get(self, request):
        day = serializers.IntegerField(min_value=1, max_value=7).run_validation(
            request.GET.get("day")
        )
        today = timezone.localdate()
        contracts = models.EmploymentContract.objects.filter(
            starts_on__lte=today
        ).exclude(ends_on__lt=today)
        days = models.DoctorSchedule.objects.filter(
            weekday=day, doctor_id__in=contracts.values("doctor_id")
        ).select_related("doctor")
        rows = [
            dict(doctor=d.doctor.full_name, starts_at=d.starts_at, ends_at=d.ends_at)
            for d in days
        ]
        return Response(dict(working_doctors_count=len(rows), results=rows))


class AppointmentsCountByDateView(Analytics):
    def get(self, request):
        return Response(
            models.Appointment.objects.values(date=TruncDate("visited_at"))
            .annotate(appointments_count=Count("pk"))
            .order_by("date")
        )


class RevenueByDayAndDoctorView(Analytics):
    def get(self, request):
        rows = (
            models.AppointmentService.objects.values(
                date=TruncDate("appointment__visited_at"),
                doctor_id=F("appointment__contract__doctor_id"),
            )
            .annotate(total_revenue=Sum(F("unit_price") * F("quantity")))
            .order_by("date", "doctor_id")
        )
        doctors = models.Doctor.objects.in_bulk()
        return Response(
            [{**row, "doctor": doctors[row["doctor_id"]].full_name} for row in rows]
        )


class PaidPatientsListView(Analytics):
    def get(self, request):
        visits = (
            self.visits()
            .filter(payment__isnull=False)
            .order_by("patient", "visited_at")
        )
        groups = {}
        for v in visits:
            group = groups.setdefault(
                v.patient_id, dict(full_name=v.patient.full_name, appointments=[])
            )
            group["appointments"].append(
                dict(**self.row(v), paid_at=v.payment.paid_at, method=v.payment.method)
            )
        return Response(
            dict(total_paid_patients=len(groups), results=list(groups.values()))
        )


class DoctorPeriodReportView(Analytics):
    def get(self, request):
        start, end = [
            serializers.DateField().run_validation(request.GET.get(k))
            for k in ("start_date", "end_date")
        ]
        if start > end:
            raise ValidationError("Начало периода позже окончания.")
        groups = defaultdict(list)
        for visit in self.visits().filter(visited_at__date__range=(start, end)):
            groups[visit.contract.doctor_id].append(self.row(visit))
        reports = []
        for doctor in models.Doctor.objects.all():
            rows = groups[doctor.pk]
            income = sum((r["total_cost"] for r in rows if r["paid"]), Decimal("0.00"))
            reports.append(
                dict(doctor=doctor.full_name, appointments=rows, income=income)
            )
        return Response(
            dict(results=reports, total_clinic_income=sum(r["income"] for r in reports))
        )
