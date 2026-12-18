"""Заполнение базы демонстрационными данными.

Запуск:
    python manage.py seed_data

Команда идемпотентна: повторный запуск не создаёт дубликаты.
"""

from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from agency.models import (
    Client,
    Executor,
    Material,
    Order,
    OrderItem,
    PaymentOrder,
    Service,
    ServiceMaterial,
    ServiceType,
    Unit,
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Заполнить базу демонстрационными данными рекламного агентства'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Создание пользователей...')
        self._user(
            'admin', 'Админ', 'Системный', is_superuser=True, is_staff=True,
            role='admin', phone='+79990000000',
        )
        self._user(
            'manager', 'Мария', 'Менеджерова', is_staff=True,
            role='manager', phone='+79990000001',
        )
        self._user(
            'executor', 'Пётр', 'Петров', role='executor', phone='+79990000002',
        )

        self.stdout.write('Создание клиентов...')
        clients = [
            self._client(
                'ООО Ромашка', 'Иван Иванов',
                '+79991110001', 'romashka@example.com',
            ),
            self._client(
                'ООО Вектор', 'Ольга Смирнова',
                '+79991110002', 'vector@example.com',
            ),
            self._client(
                'ИП Кузнецов', 'Алексей Кузнецов',
                '+79991110003', 'kuznetsov@example.com',
            ),
        ]

        self.stdout.write('Создание исполнителей...')
        executors = [
            self._executor(
                'Петров', 'Пётр', 'Сергеевич', 'Дизайнер',
                '+79992220001', 'petrov@agency.example',
            ),
            self._executor(
                'Сидорова', 'Анна', 'Игоревна', 'Менеджер проектов',
                '+79992220002', 'sidorova@agency.example',
            ),
            self._executor(
                'Козлов', 'Дмитрий', 'Олегович', 'Печатник',
                '+79992220003', 'kozlov@agency.example',
            ),
        ]

        self.stdout.write('Создание справочников...')
        printing = self._type('Полиграфия')
        outdoor = self._type('Наружная реклама')
        digital = self._type('Digital')

        piece = self._unit('Штука', 'шт')
        service_unit = self._unit('Услуга', 'усл')
        square_meter = self._unit('Квадратный метр', 'м2')
        hour = self._unit('Час', 'ч')

        paper = self._material('Бумага')
        paint = self._material('Краска')
        banner = self._material('Баннерная ткань')

        self.stdout.write('Создание услуг...')
        services = {
            'PRINT-01': self._service(
                'PRINT-01', 'Печать листовок', printing, piece,
                Decimal('15.00'), [paper, paint],
            ),
            'PRINT-02': self._service(
                'PRINT-02', 'Печать визиток', printing, piece,
                Decimal('8.50'), [paper, paint],
            ),
            'OUT-01': self._service(
                'OUT-01', 'Баннер на фасад', outdoor, square_meter,
                Decimal('1200.00'), [banner, paint],
            ),
            'DIG-01': self._service(
                'DIG-01', 'Ведение соцсетей', digital, service_unit,
                Decimal('25000.00'), [],
            ),
            'DIG-02': self._service(
                'DIG-02', 'Разработка макета', digital, hour,
                Decimal('2500.00'), [],
            ),
        }

        self.stdout.write('Создание заказов...')
        today = date.today()
        orders = [
            self._order(
                clients[0], today - timedelta(days=30), 'completed',
                'Печать рекламных материалов', today - timedelta(days=29),
                [
                    (services['PRINT-01'], executors[2], Decimal('5000.00'),
                     Decimal('15.00')),
                    (services['PRINT-02'], executors[2], Decimal('1000.00'),
                     Decimal('8.50')),
                ],
                ('PP-2026-001', today - timedelta(days=28), Decimal('83500.00'),
                 today - timedelta(days=20)),
            ),
            self._order(
                clients[1], today - timedelta(days=14), 'in_progress',
                'Оформление фасада', today - timedelta(days=13),
                [
                    (services['OUT-01'], executors[0], Decimal('20.00'),
                     Decimal('1200.00')),
                ],
                ('PP-2026-002', today - timedelta(days=12), Decimal('24000.00'),
                 None),
            ),
            self._order(
                clients[2], today - timedelta(days=7), 'concluded',
                'Продвижение в соцсетях', today - timedelta(days=6),
                [
                    (services['DIG-01'], executors[1], Decimal('1.00'),
                     Decimal('25000.00')),
                    (services['DIG-02'], executors[0], Decimal('6.00'),
                     Decimal('2500.00')),
                ],
                None,
            ),
            self._order(
                clients[0], today, 'new',
                'Новая заявка на листовки', None,
                [],
                None,
            ),
        ]

        self.stdout.write(self.style.SUCCESS(
            'Готово: пользователи, клиенты, исполнители, справочники, '
            f'услуги ({len(services)}) и заказы ({len(orders)}).'
        ))

    def _user(self, username, first_name, last_name, **extra):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'email': f'{username}@agency.example',
                **extra,
            },
        )
        if created:
            user.set_password('pass12345' if username != 'admin' else 'admin12345')
            user.save()
        return user

    def _client(self, company_name, contact_person, phone, email):
        client, _ = Client.objects.get_or_create(
            company_name=company_name,
            defaults={
                'contact_person': contact_person,
                'phone': phone,
                'email': email,
            },
        )
        return client

    def _executor(self, last_name, first_name, patronymic, position, phone, email):
        executor, _ = Executor.objects.get_or_create(
            last_name=last_name,
            first_name=first_name,
            defaults={
                'patronymic': patronymic,
                'position': position,
                'phone': phone,
                'email': email,
            },
        )
        return executor

    def _type(self, name):
        return ServiceType.objects.get_or_create(name=name)[0]

    def _unit(self, name, short_name):
        return Unit.objects.get_or_create(
            name=name, defaults={'short_name': short_name},
        )[0]

    def _material(self, name):
        return Material.objects.get_or_create(name=name)[0]

    def _service(self, code, name, service_type, unit, price, materials):
        service, _ = Service.objects.get_or_create(
            code=code,
            defaults={
                'name': name,
                'service_type': service_type,
                'unit': unit,
                'price': price,
            },
        )
        for material in materials:
            ServiceMaterial.objects.get_or_create(
                service=service, material=material,
            )
        return service

    def _order(self, client, order_date, status, note, contract_date,
               items, payment):
        order, created = Order.objects.get_or_create(
            client=client,
            order_date=order_date,
            note=note,
            defaults={'status': status, 'contract_date': contract_date},
        )
        if created:
            for service, executor, quantity, unit_price in items:
                OrderItem.objects.create(
                    order=order,
                    service=service,
                    executor=executor,
                    quantity=quantity,
                    unit_price=unit_price,
                )
            if payment:
                number, issued_date, amount, paid_date = payment
                PaymentOrder.objects.create(
                    order=order,
                    number=number,
                    issued_date=issued_date,
                    amount=amount,
                    paid_date=paid_date,
                )
        return order
