"""Тесты REST API лабораторной работы 3."""

from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import (
    Client,
    Executor,
    Order,
    OrderItem,
    PaymentOrder,
    Service,
    ServiceType,
    Unit,
)

User = get_user_model()


class AuthTests(APITestCase):
    def test_registration_and_token_login(self):
        response = self.client.post('/auth/users/', {
            'username': 'newuser',
            'password': 'strong-pass-123',
            'email': 'new@example.com',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.post('/auth/token/login/', {
            'username': 'newuser',
            'password': 'strong-pass-123',
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('auth_token', response.data)

    def test_current_user_returns_custom_fields(self):
        user = User.objects.create_user(
            username='manager', password='pass-12345', phone='+79990000000',
            role='manager',
        )
        token = Token.objects.create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

        response = self.client.get('/auth/users/me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'manager')
        self.assertEqual(response.data['phone'], '+79990000000')
        self.assertEqual(response.data['role'], 'manager')


class OrderApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='manager', password='pass-12345', role='manager',
        )
        cls.client_obj = Client.objects.create(
            company_name='ООО Ромашка',
            contact_person='Иван Иванов',
            phone='+79990000001',
            email='romashka@example.com',
        )
        cls.executor = Executor.objects.create(
            last_name='Петров', first_name='Пётр', position='Дизайнер',
            phone='+79990000002', email='petrov@example.com',
        )
        unit = Unit.objects.create(name='Услуга', short_name='усл')
        service_type = ServiceType.objects.create(name='Полиграфия')
        cls.service = Service.objects.create(
            code='PRINT-01', name='Печать листовок',
            service_type=service_type, unit=unit,
            price=Decimal('15.00'),
        )

    def setUp(self):
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    def test_anonymous_read_allowed_and_write_denied(self):
        self.client.credentials()
        response = self.client.get('/api/services/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.post('/api/clients/', {
            'company_name': 'X', 'contact_person': 'Y',
            'phone': '1', 'email': 'x@example.com',
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_order_with_item_and_payment(self):
        response = self.client.post('/api/orders/', {
            'client': self.client_obj.pk,
            'order_date': date.today().isoformat(),
            'status': 'new',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        order_id = response.data['id']

        response = self.client.post('/api/order-items/', {
            'order': order_id,
            'service': self.service.pk,
            'executor': self.executor.pk,
            'quantity': '10.00',
            'unit_price': '15.00',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.post('/api/payment-orders/', {
            'order': order_id,
            'number': 'PP-001',
            'issued_date': date.today().isoformat(),
            'amount': '150.00',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.get(f'/api/orders/{order_id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(response.data['total_amount']), Decimal('150.00'))

    def test_duplicate_payment_rejected(self):
        order = Order.objects.create(client=self.client_obj)
        PaymentOrder.objects.create(
            order=order, number='PP-001', issued_date=date.today(),
            amount=Decimal('100.00'),
        )
        response = self.client.post('/api/payment-orders/', {
            'order': order.pk,
            'number': 'PP-002',
            'issued_date': date.today().isoformat(),
            'amount': '100.00',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_item_quantity_must_be_positive(self):
        order = Order.objects.create(client=self.client_obj)
        response = self.client.post('/api/order-items/', {
            'order': order.pk,
            'service': self.service.pk,
            'executor': self.executor.pk,
            'quantity': '0',
            'unit_price': '15.00',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_order_service_rejected(self):
        order = Order.objects.create(client=self.client_obj)
        OrderItem.objects.create(
            order=order, service=self.service, executor=self.executor,
            quantity=Decimal('1.00'), unit_price=Decimal('15.00'),
        )
        response = self.client.post('/api/order-items/', {
            'order': order.pk,
            'service': self.service.pk,
            'executor': self.executor.pk,
            'quantity': '2.00',
            'unit_price': '15.00',
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
