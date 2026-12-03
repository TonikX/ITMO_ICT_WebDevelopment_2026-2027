from datetime import date, datetime, timezone
from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import (
    Appointment, AppointmentService, Cabinet, Doctor, MedicalCard,
    Patient, Payment, Service, Specialty,
)


class ClinicApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.staff = users.create_user('worker', is_staff=True)
        cls.patient_user = users.create_user('patient')
        cls.other_user = users.create_user('other')
        cls.day = date(2026, 11, 20)
        cls.specialty = Specialty.objects.create(name='Терапевт')
        cls.doctor = Doctor.objects.create(
            first_name='Анна', last_name='Соколова',
            employment_start_date=cls.day, specialty=cls.specialty,
        )
        other_doctor = Doctor.objects.create(
            first_name='Мария', last_name='Орлова',
            employment_start_date=cls.day,
            specialty=Specialty.objects.create(name='Отоларинголог'),
        )
        cabinet = Cabinet.objects.create(number='101')
        cls.own, cls.other = [
            Appointment.objects.create(
                doctor=doctor,
                cabinet=cabinet,
                date_time=datetime(2026, 11, 20, 10, tzinfo=timezone.utc),
                medical_card=MedicalCard.objects.create(
                    number=user.username,
                    patient=Patient.objects.create(
                        user=user, first_name='Пациент', last_name=user.username,
                        birth_date=date(1990, 1, 1),
                    ),
                    created_at=cls.day,
                ),
            )
            for user, doctor in ((cls.patient_user, cls.doctor), (cls.other_user, other_doctor))
        ]

    def change_status(self, appointment, new_status):
        return self.client.post(
            f'/api/appointments/{appointment.pk}/status/', {'status': new_status}, format='json'
        )

    def test_patient_can_only_cancel_own_appointment(self):
        self.client.force_authenticate(self.patient_user)
        response = self.client.get('/api/appointments/')
        self.assertEqual([row['id'] for row in response.data], [self.own.pk])
        self.assertEqual(self.change_status(self.other, 'cancelled').status_code, 404)
        self.assertEqual(self.change_status(self.own, 'completed').status_code, 403)
        self.assertEqual(self.client.patch(f'/api/appointments/{self.own.pk}/', {}).status_code, 403)
        self.assertEqual(self.client.get('/api/patients/').status_code, 403)
        self.assertEqual(self.client.get('/api/analytics/paid-patients/').status_code, 403)
        response = self.change_status(self.own, 'cancelled')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status_label'], 'Отменён')
        self.assertEqual(self.client.get('/api/appointments/').data[0]['status'], 'cancelled')
        self.assertEqual(self.change_status(self.own, 'cancelled').status_code, 400)

    def test_staff_can_complete_or_cancel_a_planned_appointment(self):
        self.client.force_authenticate(self.staff)
        for removed_status in ('waiting', 'inProgress'):
            self.assertEqual(self.change_status(self.own, removed_status).status_code, 400)

        response = self.change_status(self.own, 'completed')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status_label'], 'Завершён')
        self.assertEqual(self.change_status(self.own, 'cancelled').status_code, 400)
        self.assertEqual(self.change_status(self.other, 'cancelled').status_code, 200)
        self.assertEqual(self.change_status(self.other, 'completed').status_code, 400)
        self.own.refresh_from_db()
        self.assertEqual(self.own.status, 'completed')

    def test_working_shift_requires_lunch_within_shift(self):
        self.client.force_authenticate(self.staff)
        fields = {
            'doctor': self.doctor.pk, 'date': self.day.isoformat(), 'is_working_day': True,
            'start_time': '09:00', 'end_time': '18:00',
        }
        self.assertEqual(self.client.post('/api/schedules/', fields).status_code, 400)
        fields.update(break_start='13:00', break_end='19:00')
        self.assertEqual(self.client.post('/api/schedules/', fields).status_code, 400)
        fields['break_end'] = '14:00'
        self.assertEqual(self.client.post('/api/schedules/', fields).status_code, 201)
        self.client.force_authenticate(self.patient_user)
        response = self.client.get('/api/schedules/')
        self.assertEqual(response.data[0]['break_start'], '13:00:00')
        self.assertEqual(response.data[0]['specialty_name'], self.specialty.name)
        self.assertEqual(self.client.post('/api/schedules/', fields).status_code, 403)

    def test_report_combines_filters_and_uses_actual_payment(self):
        Appointment.objects.filter(pk=self.own.pk).update(status='completed')
        Appointment.objects.filter(pk=self.other.pk).update(status='cancelled')
        service = Service.objects.create(name='Консультация', price=1000)
        for appointment in (self.own, self.other):
            AppointmentService.objects.create(
                appointment=appointment, service=service, quantity=2, price_at_appointment=1000,
            )
            Payment.objects.create(
                appointment=appointment, amount=1250, date_time=appointment.date_time,
                payment_method='Карта',
            )

        self.client.force_authenticate(self.staff)
        params = {'start_date': str(self.day), 'end_date': str(self.day), 'payment': 'paid'}
        response = self.client.get('/api/reports/doctors/', params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Decimal(response.data['clinic_income']), Decimal('1250.00'))
        self.assertEqual(sum(row['appointments_count'] for row in response.data['doctors']), 1)
        params.update(specialty_id=self.specialty.pk, doctor_id=self.doctor.pk)
        response = self.client.get('/api/reports/doctors/', params)
        doctor, = response.data['doctors']
        self.assertEqual(doctor['doctor_id'], self.doctor.pk)
        self.assertEqual(Decimal(doctor['patients'][0]['total_cost']), Decimal('2000.00'))
        params['payment'] = 'unpaid'
        response = self.client.get('/api/reports/doctors/', params)
        self.assertEqual(response.data['doctors'][0]['appointments_count'], 0)

        self.client.force_authenticate(self.patient_user)
        self.assertEqual(self.client.get('/api/reports/doctors/', params).status_code, 403)

    def test_registration_cannot_grant_staff_access_and_profile_can_be_updated(self):
        credentials = {'username': 'new_patient', 'password': '1234'}
        response = self.client.post('/auth/users/', {
            **credentials, 'email': 'patient@example.test', 'is_staff': True,
        })
        self.assertEqual(response.status_code, 201)
        login = self.client.post('/auth/token/login/', credentials)
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['auth_token']}")
        response = self.client.patch('/auth/users/me/', {
            'email': 'updated@example.test', 'username': 'updated_patient', 'is_staff': True,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['is_staff'])
        self.assertEqual(response.data['email'], 'updated@example.test')
        self.assertEqual(response.data['username'], 'updated_patient')
        self.assertEqual(self.client.get('/api/appointments/').data, [])
