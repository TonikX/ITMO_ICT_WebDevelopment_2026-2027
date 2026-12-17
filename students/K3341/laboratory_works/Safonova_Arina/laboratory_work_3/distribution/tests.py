from datetime import date, timedelta
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase
from .models import Newspaper, NewspaperIssue, PrintingHouse, PostOffice, PrintRun, Delivery


class DistributionTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='owner', password='test-password-123')
        self.client.force_authenticate(self.user)
        self.paper = Newspaper.objects.create(
            title='Газета',
            publication_index='100',
            editor_last_name='Иванов',
            editor_first_name='Иван',
            editor_patronymic='Иванович',
            price='20.00',
            owner=self.user,
        )
        self.issue = NewspaperIssue.objects.create(
            newspaper=self.paper, issue_number='1', release_date=date(2026, 1, 1), price='20.00'
        )
        self.house = PrintingHouse.objects.create(name='Первая', address='Адрес 1')
        self.other = PrintingHouse.objects.create(name='Вторая', address='Адрес 2')
        self.office = PostOffice.objects.create(number='1', address='Почта 1', owner=self.user)
        self.run = PrintRun.objects.create(
            issue=self.issue, printing_house=self.house, circulation=100, planned_print_date=date(2026, 1, 1)
        )
        self.delivery = Delivery.objects.create(
            print_run=self.run, post_office=self.office, quantity=40, planned_delivery_date=date(2026, 1, 2)
        )

    def complete(self):
        printed = timezone.now() - timedelta(days=2)
        delivered = printed + timedelta(hours=1)
        self.assertEqual(
            self.client.patch(
                f'/api/print-runs/{self.run.pk}/', {'status': 'printed', 'printed_at': printed.isoformat()}
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.patch(
                f'/api/deliveries/{self.delivery.pk}/',
                {'status': 'delivered', 'delivered_at': delivered.isoformat()},
            ).status_code,
            200,
        )

    def test_authentication_and_owner(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get('/api/newspapers/').status_code, 401)
        self.assertEqual(
            self.client.post(
                '/auth/users/', {'username': 'new', 'password': 'test-password-456'}
            ).status_code,
            201,
        )
        login = self.client.post('/auth/token/login/', {'username': 'new', 'password': 'test-password-456'})
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + login.data['auth_token'])
        me = self.client.get('/auth/users/me/')
        self.assertEqual(me.data['username'], 'new')
        created = self.client.post(
            '/api/post-offices/', {'number': '2', 'address': 'Почта 2', 'owner': self.user.pk}
        )
        self.assertEqual(created.data['owner'], me.data['id'])
        self.assertEqual(
            self.client.patch(f'/api/newspapers/{self.paper.pk}/', {'title': 'Чужая'}).status_code, 403
        )
        self.assertEqual(self.client.post('/auth/token/logout/').status_code, 204)
        self.assertEqual(self.client.get('/auth/users/me/').status_code, 401)

    def test_crud_price_and_nested_relations(self):
        response = self.client.patch(
            f'/api/newspapers/{self.paper.pk}/', {'price': '30.00', 'publication_index': '101'}
        )
        self.assertEqual(response.status_code, 200)
        self.issue.refresh_from_db()
        self.assertEqual(str(self.issue.price), '20.00')
        self.assertEqual(len(self.client.get(f'/api/newspapers/{self.paper.pk}/').data['issues']), 1)
        self.assertEqual(len(self.client.get(f'/api/issues/{self.issue.pk}/').data['printing_houses']), 1)
        self.assertEqual(
            self.client.get(f'/api/newspapers/{self.paper.pk}/certificate/').data['publication_index'], '101'
        )
        self.assertEqual(self.client.delete(f'/api/newspapers/{self.paper.pk}/').status_code, 400)
        created = self.client.post('/api/printing-houses/', {'name': 'Новая', 'address': 'Адрес 3'})
        self.assertEqual(created.status_code, 201)
        self.assertEqual(self.client.delete(f"/api/printing-houses/{created.data['id']}/").status_code, 204)

    def test_constraints_and_update_rollback(self):
        url = f'/api/deliveries/{self.delivery.pk}/'
        for data in [
            {'quantity': 101},
            {'quantity': 0},
            {'planned_delivery_date': '2025-12-31'},
            {'status': 'delivered', 'delivered_at': timezone.now().isoformat()},
        ]:
            self.assertEqual(self.client.patch(url, data).status_code, 400)
        response = self.client.patch(f'/api/print-runs/{self.run.pk}/', {'planned_print_date': '2026-01-03'})
        self.assertEqual(response.status_code, 400)
        self.run.refresh_from_db()
        self.assertEqual(self.run.planned_print_date, date(2026, 1, 1))
        self.assertEqual(
            self.client.patch(f'/api/print-runs/{self.run.pk}/', {'circulation': 39}).status_code, 400
        )
        self.assertEqual(
            self.client.patch(f'/api/newspapers/{self.paper.pk}/', {'price': '-1'}).status_code, 400
        )
        self.assertEqual(
            self.client.post(
                '/api/issues/',
                {
                    'newspaper': self.paper.pk,
                    'issue_number': '1',
                    'release_date': '2026-01-01',
                    'price': '20.00',
                },
            ).status_code,
            400,
        )
        self.complete()
        self.assertEqual(
            self.client.patch(url, {'status': 'cancelled', 'delivered_at': None}, format='json').status_code,
            400,
        )
        self.assertEqual(self.client.delete(url).status_code, 400)
        self.assertEqual(
            self.client.patch(
                f'/api/print-runs/{self.run.pk}/', {'status': 'cancelled', 'printed_at': None}, format='json'
            ).status_code,
            400,
        )

    def test_close_transfers_plans_and_preserves_completed(self):
        self.complete()
        planned = PrintRun.objects.create(
            issue=self.issue, printing_house=self.house, circulation=50, planned_print_date=date(2026, 2, 1)
        )
        Delivery.objects.create(
            print_run=planned, post_office=self.office, quantity=50, planned_delivery_date=date(2026, 2, 2)
        )
        url = f'/api/printing-houses/{self.house.pk}/close/'
        self.assertEqual(
            self.client.post(url, {'replacement_printing_house': self.house.pk}).status_code, 400
        )
        self.assertEqual(
            self.client.post(url, {'replacement_printing_house': self.other.pk}).status_code, 200
        )
        planned.refresh_from_db()
        self.assertEqual(planned.status, 'cancelled')
        self.assertEqual(planned.deliveries.get().status, 'cancelled')
        moved = self.other.print_runs.get()
        self.assertEqual(moved.issue_id, self.issue.pk)
        self.assertEqual(moved.circulation, 50)
        self.assertEqual(moved.deliveries.get().quantity, 50)
        self.assertEqual(moved.deliveries.get().planned_delivery_date, date(2026, 2, 2))
        self.run.refresh_from_db()
        self.assertEqual(self.run.status, 'printed')
        self.assertEqual(
            self.client.post(
                '/api/print-runs/',
                {
                    'issue': self.issue.pk,
                    'printing_house': self.house.pk,
                    'circulation': 5,
                    'planned_print_date': '2026-03-01',
                },
            ).status_code,
            400,
        )
        response = self.client.post(
            '/api/deliveries/',
            {
                'print_run': self.run.pk,
                'post_office': self.office.pk,
                'quantity': 10,
                'planned_delivery_date': '2026-01-02',
                'status': 'delivered',
                'delivered_at': timezone.now().isoformat(),
            },
        )
        self.assertEqual(response.status_code, 201)

    def test_close_rollback(self):
        with patch('distribution.views.Delivery.objects.create', side_effect=RuntimeError('test failure')):
            with self.assertRaises(RuntimeError):
                self.client.post(
                    f'/api/printing-houses/{self.house.pk}/close/',
                    {'replacement_printing_house': self.other.pk},
                )
        self.house.refresh_from_db()
        self.run.refresh_from_db()
        self.assertIsNone(self.house.closed_at)
        self.assertEqual(self.run.status, 'planned')
        self.assertEqual(self.other.print_runs.count(), 0)

    def test_analytics_report_no_double_counting(self):
        self.complete()
        Delivery.objects.create(
            print_run=self.run,
            post_office=self.office,
            quantity=20,
            planned_delivery_date=date(2026, 1, 2),
            status='delivered',
            delivered_at=timezone.now(),
        )
        urls = [
            f'/api/analytics/printing-addresses/?newspaper={self.paper.pk}',
            f'/api/analytics/largest-editor/?printing_house={self.house.pk}',
            '/api/analytics/expensive-destinations/?price=10',
            '/api/analytics/small-deliveries/?quantity=61',
            f'/api/analytics/newspaper-destinations/?newspaper={self.paper.pk}&address=Адрес 1',
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data), 1)
        self.assertEqual(self.client.get('/api/analytics/small-deliveries/?quantity=50').data, [])
        result = self.client.get('/api/report/').data[0]
        self.assertEqual(result['total_circulation'], 100)
        self.assertEqual(result['newspaper_count'], 1)
        self.assertEqual(result['deliveries'][0]['quantity'], 60)
        result = self.client.get('/api/report/?date_from=2000-01-01&date_to=2000-12-31').data[0]
        self.assertEqual(result['total_circulation'], 0)
        self.assertEqual(result['deliveries'], [])
        self.assertEqual(self.client.get('/api/report/?date_from=wrong').status_code, 400)

    def test_owner_is_taken_from_token_for_both_models(self):
        other = get_user_model().objects.create_user(username='other')
        self.client.force_authenticate(other)
        paper = {
            'title': 'Новости',
            'publication_index': '102',
            'price': '19.00',
            'editor_first_name': 'Ольга',
            'editor_last_name': 'Орлова',
            'editor_patronymic': 'Олеговна',
        }
        office = {'number': '3', 'address': 'Улица Мира, 1'}
        for resource, fields in [('newspapers', paper), ('post-offices', office)]:
            url = f'/api/{resource}/'
            response = self.client.post(url, {**fields, 'owner': self.user.pk})
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.data['owner'], other.pk)
            detail = url + str(response.data['id']) + '/'
            self.assertEqual(self.client.patch(detail, {'owner': self.user.pk}).data['owner'], other.pk)
            self.client.force_authenticate(self.user)
            self.assertEqual(self.client.get(detail).status_code, 200)
            self.assertEqual(self.client.put(detail, fields).status_code, 403)
            self.assertEqual(self.client.delete(detail).status_code, 403)
            self.client.force_authenticate(other)
            self.assertEqual(self.client.delete(detail).status_code, 204)

    def test_planned_delivery_limit(self):
        data = {
            'print_run': self.run.id,
            'post_office': self.office.id,
            'quantity': 61,
            'planned_delivery_date': '2026-01-03',
        }
        self.assertEqual(self.client.post('/api/deliveries/', data).status_code, 400)
        data['quantity'] = 60
        response = self.client.post('/api/deliveries/', data)
        self.assertEqual(response.status_code, 201)
        url = f"/api/deliveries/{response.data['id']}/"
        self.assertEqual(self.client.patch(url, {'status': 'cancelled'}).status_code, 200)
        self.assertEqual(self.client.post('/api/deliveries/', data).status_code, 201)
        self.assertEqual(self.client.get('/api/report/').data[0]['total_circulation'], 0)

    def test_period_uses_separate_print_and_delivery_dates(self):
        run_url = f'/api/print-runs/{self.run.pk}/'
        delivery_url = f'/api/deliveries/{self.delivery.pk}/'
        printed = {'status': 'printed', 'printed_at': '2026-01-01T23:50:00+03:00'}
        delivered = {'status': 'delivered', 'delivered_at': '2026-01-02T00:10:00+03:00'}
        self.assertEqual(self.client.patch(run_url, printed).status_code, 200)
        self.assertEqual(self.client.patch(delivery_url, delivered).status_code, 200)
        self.assertEqual(
            self.client.patch(run_url, {'printed_at': '2026-01-02T01:00:00+03:00'}).status_code, 400
        )
        first = self.client.get('/api/report/?date_from=2026-01-01&date_to=2026-01-01').data[0]
        self.assertEqual(first['total_circulation'], 100)
        self.assertEqual(first['deliveries'], [])
        second = self.client.get('/api/report/?date_from=2026-01-02&date_to=2026-01-02').data[0]
        self.assertEqual(second['total_circulation'], 0)
        self.assertEqual(second['deliveries'][0]['quantity'], 40)
        self.assertEqual(
            self.client.get('/api/report/?date_from=2026-02-01&date_to=2026-01-31').status_code, 400
        )

    def test_multiple_houses_and_offices(self):
        self.complete()
        office = PostOffice.objects.create(number='8', address='Почта 8', owner=self.user)
        Delivery.objects.create(
            print_run=self.run,
            post_office=office,
            quantity=60,
            planned_delivery_date=date(2026, 1, 2),
            status='delivered',
            delivered_at=timezone.now(),
        )
        for volume in [10, 20]:
            run = PrintRun.objects.create(
                issue=self.issue,
                printing_house=self.other,
                circulation=volume,
                planned_print_date=date(2026, 1, 1),
                status='printed',
                printed_at=timezone.now(),
            )
            Delivery.objects.create(
                print_run=run,
                post_office=office,
                quantity=volume,
                planned_delivery_date=date(2026, 1, 2),
                status='delivered',
                delivered_at=timezone.now(),
            )
        houses = self.client.get(f'/api/issues/{self.issue.pk}/').data['printing_houses']
        self.assertEqual(len(houses), 2)
        report = self.client.get('/api/report/').data
        self.assertEqual([row['total_circulation'] for row in report], [100, 30])
        self.assertEqual([d['quantity'] for d in report[0]['deliveries']], [40, 60])
        self.assertEqual(report[1]['deliveries'][0]['quantity'], 30)
        rows = self.client.get('/api/analytics/small-deliveries/?quantity=90').data
        self.assertEqual([row['number'] for row in rows], ['1'])
        self.client.patch(f'/api/newspapers/{self.paper.pk}/', {'price': '30.00'})
        self.assertEqual(self.client.get('/api/analytics/expensive-destinations/?price=20').data, [])
        self.assertEqual(len(self.client.get('/api/analytics/expensive-destinations/?price=19').data), 2)
