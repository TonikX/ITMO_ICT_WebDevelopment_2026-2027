from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAdminUser, IsAuthenticated, SAFE_METHODS
from rest_framework.response import Response

from .models import (
    Patient, MedicalCard, Specialty, Doctor, Cabinet,
    DoctorSchedule, Appointment, Service,
    AppointmentService, Payment
)

from .serializers import (
    PatientSerializer, MedicalCardSerializer,
    SpecialtySerializer, DoctorSerializer,
    CabinetSerializer, DoctorScheduleSerializer,
    AppointmentSerializer, ServiceSerializer,
    AppointmentServiceSerializer, PaymentSerializer
)


class StaffViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]


class StaffWriteViewSet(StaffViewSet):
    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsAuthenticated()]
        return super().get_permissions()


class PatientViewSet(StaffViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer


class MedicalCardViewSet(StaffViewSet):
    queryset = MedicalCard.objects.all()
    serializer_class = MedicalCardSerializer


class SpecialtyViewSet(StaffWriteViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer


class DoctorViewSet(StaffViewSet):
    queryset = Doctor.objects.all().prefetch_related('schedules')
    serializer_class = DoctorSerializer


class CabinetViewSet(StaffViewSet):
    queryset = Cabinet.objects.all()
    serializer_class = CabinetSerializer


class DoctorScheduleViewSet(StaffWriteViewSet):
    queryset = DoctorSchedule.objects.select_related('doctor__specialty').order_by(
        'date', 'doctor__last_name', 'doctor__first_name'
    )
    serializer_class = DoctorScheduleSerializer


class AppointmentViewSet(StaffWriteViewSet):
    queryset = (
        Appointment.objects
        .select_related('medical_card__patient', 'doctor', 'cabinet', 'payment')
        .prefetch_related('appointment_services__service', 'services')
        .order_by('date_time', 'id')
    )
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if not user.is_staff:
            queryset = queryset.filter(medical_card__patient__user=user)
        return queryset

    @action(detail=True, methods=['post'], url_path='status')
    def change_status(self, request, pk=None):
        appointment = self.get_object()
        target = request.data.get('status')
        current = appointment.status

        if not request.user.is_staff and target != Appointment.Status.CANCELLED:
            raise PermissionDenied('Пациент может только отменить свою запись.')

        if current != Appointment.Status.PLANNED or target not in (
            Appointment.Status.COMPLETED, Appointment.Status.CANCELLED,
        ):
            raise ValidationError({'detail': 'Для текущего статуса это действие недоступно.'})

        updated = Appointment.objects.filter(pk=appointment.pk, status=current).update(status=target)
        if not updated:
            return Response(
                {'detail': 'Статус уже изменился. Обновите список приёмов.'},
                status=status.HTTP_409_CONFLICT,
            )

        appointment.status = target
        return Response(self.get_serializer(appointment).data)

    def get_permissions(self):
        if self.action == 'change_status':
            return [IsAuthenticated()]
        return super().get_permissions()


class ServiceViewSet(StaffViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer


class AppointmentServiceViewSet(StaffViewSet):
    queryset = AppointmentService.objects.all()
    serializer_class = AppointmentServiceSerializer


class PaymentViewSet(StaffViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
