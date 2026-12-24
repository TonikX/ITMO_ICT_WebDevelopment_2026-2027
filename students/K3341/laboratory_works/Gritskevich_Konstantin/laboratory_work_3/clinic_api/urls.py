from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.include_format_suffixes = False
router.register(
    r"specializations", views.SpecializationViewSet, basename="specialization"
)
router.register(r"doctors", views.DoctorViewSet, basename="doctor")
router.register(r"contracts", views.EmploymentContractViewSet, basename="contract")
router.register(r"schedules", views.DoctorScheduleViewSet, basename="schedule")
router.register(r"departments", views.DepartmentViewSet, basename="department")
router.register(r"cabinets", views.CabinetViewSet, basename="cabinet")
router.register(r"patients", views.PatientViewSet, basename="patient")
router.register(r"diagnoses", views.DiagnosisViewSet, basename="diagnosis")
router.register(
    r"service-categories", views.ServiceCategoryViewSet, basename="service-category"
)
router.register(r"services", views.MedicalServiceViewSet, basename="service")
router.register(r"appointments", views.AppointmentViewSet, basename="appointment")
router.register(r"payments", views.PaymentViewSet, basename="payment")

urlpatterns = [
    path("", include(router.urls)),
    # Аналитические и агрегационные запросы (Вариант 10)
    path(
        "analytics/doctor/<int:doctor_id>/patients/",
        views.DoctorAlphabeticalPatientsView.as_view(),
        name="doctor_patients",
    ),
    path(
        "analytics/ent-patients-birth-gt-1987/",
        views.ENTPatientsBirthAfter1987View.as_view(),
        name="ent_patients_after_1987",
    ),
    path(
        "analytics/doctors-working-on-day/",
        views.DoctorsWorkingOnDayView.as_view(),
        name="doctors_working_on_day",
    ),
    path(
        "analytics/appointments-by-date/",
        views.AppointmentsCountByDateView.as_view(),
        name="appointments_by_date",
    ),
    path(
        "analytics/revenue-by-day-and-doctor/",
        views.RevenueByDayAndDoctorView.as_view(),
        name="revenue_by_day_and_doctor",
    ),
    path(
        "analytics/paid-patients/",
        views.PaidPatientsListView.as_view(),
        name="paid_patients",
    ),
    path(
        "analytics/doctors-period-report/",
        views.DoctorPeriodReportView.as_view(),
        name="doctors_period_report",
    ),
]
