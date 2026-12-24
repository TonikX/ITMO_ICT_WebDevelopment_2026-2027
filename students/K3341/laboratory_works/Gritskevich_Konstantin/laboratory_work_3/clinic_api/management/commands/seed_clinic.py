from datetime import timedelta, time, date
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction
from clinic_api import models as m


class Command(BaseCommand):
    help = "Демонстрационные данные для локальной базы"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        if not m.User.objects.filter(username="admin").exists():
            m.User.objects.create_superuser(
                "admin", "admin@example.org", "admin123", role="admin"
            )
        category, _ = m.ServiceCategory.objects.get_or_create(name="Консультации")
        today = timezone.localdate()
        for i, (last, first, sex, specialty, code, diagnosis, price) in enumerate(
            [
                (
                    "Смирнов",
                    "Алексей",
                    "M",
                    "Отоларинголог",
                    "J03.9",
                    "Острый тонзиллит",
                    2500,
                ),
                ("Кузнецова", "Марина", "F", "Терапевт", "J06.9", "ОРВИ", 3000),
                ("Орлов", "Иван", "M", "Кардиолог", "I10", "Гипертензия", 4200),
            ]
        ):
            spec, _ = m.Specialization.objects.get_or_create(name=specialty)
            doctor, _ = m.Doctor.objects.get_or_create(
                last_name=last,
                first_name=first,
                defaults=dict(
                    birth_date=date(1980 + i, 1, 1),
                    phone=f"+7900100200{i}",
                    sex=sex,
                    education="ПСПбГМУ им. Павлова",
                ),
            )
            contract, _ = m.EmploymentContract.objects.get_or_create(
                contract_number=f"ТД-0{i + 1}",
                defaults=dict(
                    doctor=doctor,
                    specialty=spec,
                    signed_on=date(2020, 1, 1),
                    starts_on=date(2020, 1, 1),
                ),
            )
            for day in range(1 + i, 6 + i):
                m.DoctorSchedule.objects.get_or_create(
                    doctor=doctor,
                    weekday=day,
                    defaults=dict(starts_at=time(9), ends_at=time(17)),
                )
            dept, _ = m.Department.objects.get_or_create(name="Поликлиника")
            room, _ = m.Cabinet.objects.get_or_create(
                number=str(201 + i),
                defaults=dict(
                    department=dept,
                    responsible_doctor=doctor,
                    working_hours="08:00 – 20:00",
                    internal_phone=str(201 + i),
                ),
            )
            diag, _ = m.Diagnosis.objects.get_or_create(
                icd10_code=code, defaults=dict(name=diagnosis)
            )
            service, _ = m.MedicalService.objects.get_or_create(
                code=f"К-0{i + 1}",
                defaults=dict(
                    name=f"{specialty} · консультация",
                    category=category,
                    current_price=price,
                ),
            )
            for j, (surname, name, gender) in enumerate(
                [("Борисов", "Борис", "M"), ("Андреева", "Елена", "F")]
            ):
                n = i * 2 + j
                patient, _ = m.Patient.objects.get_or_create(
                    card_number=f"МК-00{n + 1}",
                    defaults=dict(
                        last_name=surname,
                        first_name=name,
                        middle_name=["Сергеевич", "Александрович", "Владимирович"][i]
                        if not j
                        else ["Сергеевна", "Александровна", "Владимировна"][i],
                        sex=gender,
                        birth_date=date(1995 - 15 * j, 5 + i, 20),
                        phone=f"+7911000123{n}",
                        address=f"Санкт-Петербург, ул. Садовая, {n + 1}",
                        passport_number=f"4000 11000{n}",
                        card_opened_on=today - timedelta(days=30),
                    ),
                )
                if not patient.appointments.exists():
                    visit = patient.appointments.create(
                        contract=contract,
                        cabinet=room,
                        diagnosis=diag,
                        visited_at=timezone.localtime().replace(
                            hour=10 + j, minute=0, second=0, microsecond=0
                        )
                        - timedelta(days=i + 1),
                        patient_condition="Удовлетворительное",
                        recommendations="Повторный осмотр через неделю",
                    )
                    visit.appointment_services.create(
                        service=service, unit_price=service.current_price
                    )
                    if not j:
                        m.Payment.objects.create(
                            appointment=visit,
                            method="card",
                            paid_at=visit.visited_at + timedelta(minutes=30),
                        )
