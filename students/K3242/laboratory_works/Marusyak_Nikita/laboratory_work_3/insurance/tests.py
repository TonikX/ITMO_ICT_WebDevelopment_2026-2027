from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from .models import Organization, Person, Agent, InsuranceContract, ContractRate, ContractMember, InsuranceCase, EmploymentContract


class InsuranceTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', verbosity=0)
        cls.director = get_user_model().objects.create_user(username='director', password='SecureTestPass!41', is_staff=True)
        cls.operator = get_user_model().objects.create_user(username='operator', password='SecureTestPass!42')
        cls.today = timezone.localdate()
        cls.alpha = Organization.objects.get(code='DEMO-001')
        cls.beta = Organization.objects.get(code='DEMO-002')
        cls.person = Person.objects.get(full_name='Иванов Иван Иванович')
        cls.agent = Agent.objects.get(passport='DEMO-PASS-1')
        cls.former = Agent.objects.get(passport='DEMO-PASS-3')
        cls.c1 = InsuranceContract.objects.get(number='DEMO-C1')
        cls.c2 = InsuranceContract.objects.get(number='DEMO-C2')
        cls.i1 = InsuranceContract.objects.get(number='DEMO-I1')

    def setUp(self):
        self.client.force_authenticate(user=self.director)

    def period(self):
        return {'date_from': (self.today-timedelta(days=60)).isoformat(), 'date_to': self.today.isoformat()}

    def test_related_organizations_only_active(self):
        response = self.client.get(f'/api/analytics/organizations/{self.alpha.pk}/related/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([r['id'] for r in response.data], [self.beta.pk])

    def test_agent_contract_counts_and_zero(self):
        response = self.client.get('/api/analytics/agents/contracts/', self.period())
        self.assertEqual(response.status_code, 200)
        rows = {r['agent_id']: r for r in response.data}
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[self.agent.pk]['individual_count'], 1)
        self.assertEqual(rows[self.agent.pk]['collective_count'], 2)
        self.assertEqual(rows[self.former.pk]['individual_count'], 1)
        empty = Agent.objects.get(passport='DEMO-PASS-4')
        self.assertEqual(rows[empty.pk]['total_count'], 0)

    def test_colleagues_in_active_contracts(self):
        response = self.client.get(f'/api/analytics/persons/{self.person.pk}/colleagues/')
        self.assertEqual(response.status_code, 200)
        rows = {r['number']: r for r in response.data}
        self.assertEqual(set(rows), {'DEMO-C1', 'DEMO-C2'})
        self.assertEqual(len(rows['DEMO-C1']['employees']), 3)
        self.assertEqual(len(rows['DEMO-C2']['employees']), 2)
        self.assertIn(self.person.pk, [m['person']['id'] for m in rows['DEMO-C1']['employees']])

    def test_payouts_only_approved_by_period(self):
        response = self.client.get('/api/analytics/case-payouts/', self.period())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {'individual': '12000.00', 'collective': '25000.00'})
        empty = self.client.get('/api/analytics/case-payouts/', {'date_from': self.today.isoformat(), 'date_to': self.today.isoformat()})
        self.assertEqual(empty.data, {'individual': '0.00', 'collective': '0.00'})

    def test_organization_contract_requisites_and_totals(self):
        response = self.client.get('/api/analytics/organization-contracts/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 4)
        org = next(r for r in response.data if r['organization']['id'] == self.alpha.pk)
        self.assertEqual(org['category_sum'], '450000.00')
        self.assertEqual(org['total_insured_sum'], '350000.00')
        self.assertEqual(org['total_payout'], '25000.00')
        self.assertEqual(org['contracts'][0]['number'], 'DEMO-C1')
        self.assertEqual(sum(r['employee_count'] for r in org['contracts'][0]['categories']), 3)

    def test_company_report_distinguishes_working_and_former(self):
        response = self.client.get('/api/reports/company/')
        self.assertEqual(response.status_code, 200)
        report = response.data
        self.assertEqual(len(report['agents']), 3)
        self.assertNotIn(self.former.pk, [r['agent_id'] for r in report['agents']])
        row = next(r for r in report['agents'] if r['agent_id'] == self.agent.pk)
        self.assertEqual(row['total_count'], 3)
        self.assertEqual(row['total_insured_sum'], '820000.00')
        self.assertEqual(report['working_agents_total']['total_count'], 5)
        self.assertEqual(report['working_agents_total']['total_insured_sum'], '1210000.00')
        self.assertEqual(report['company_total']['total_count'], 6)
        self.assertEqual(report['company_total']['collective'], {'count': 3, 'insured_sum': '1000000.00'})
        self.assertEqual(report['company_total']['individual'], {'count': 3, 'insured_sum': '290000.00'})
        self.assertEqual(report['company_total']['total_insured_sum'], '1290000.00')

    def test_nested_one_to_many(self):
        response = self.client.get(f'/api/agents/{self.agent.pk}/contracts/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['contracts']), 4)
        self.assertIn('number', response.data['contracts'][0])

    def test_nested_many_to_many(self):
        response = self.client.get(f'/api/contracts/{self.c1.pk}/employees/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['employees']), 3)
        self.assertEqual(len(response.data['rates']), 3)
        self.assertEqual(response.data['members'][0]['rate']['category']['name'], 'Первая')
        self.assertIn('full_name', response.data['employees'][0])

    def test_bad_parameters(self):
        for url, params in [('/api/reports/company/', {'date': 'bad'}),
                            ('/api/analytics/agents/contracts/', {}),
                            ('/api/analytics/case-payouts/', {'date_from': '2026-12-02', 'date_to': '2026-12-01'})]:
            self.assertEqual(self.client.get(url, params).status_code, 400)
        self.assertEqual(self.client.get('/api/analytics/organizations/999999/related/').status_code, 404)

    def test_no_anonymous_business_access(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get('/api/contracts/').status_code, 401)

    def test_director_hire_fire_and_permissions(self):
        self.client.force_authenticate(user=self.operator)
        self.assertEqual(self.client.post(f'/api/agents/{self.former.pk}/hire/', {}, format='json').status_code, 403)
        self.assertEqual(self.client.post(f'/api/agents/{self.agent.pk}/fire/', {}, format='json').status_code, 403)
        self.client.force_authenticate(user=self.director)
        data = {'number': 'NEW-EMP', 'signed_at': self.today.isoformat(), 'start_date': self.today.isoformat()}
        hired = self.client.post(f'/api/agents/{self.former.pk}/hire/', data, format='json')
        self.assertEqual(hired.status_code, 201, hired.data)
        self.assertEqual(self.client.post(f'/api/agents/{self.former.pk}/hire/', dict(data, number='OVERLAP'), format='json').status_code, 400)
        fired = self.client.post(f'/api/agents/{self.former.pk}/fire/', {'date': self.today.isoformat()}, format='json')
        self.assertEqual(fired.status_code, 200, fired.data)
        self.assertEqual(EmploymentContract.objects.get(pk=hired.data['id']).end_date, self.today)
        self.assertEqual(self.client.post(f'/api/agents/{self.former.pk}/fire/', {'date': (self.today+timedelta(days=1)).isoformat()}, format='json').status_code, 400)

    def test_invalid_contract_and_rate(self):
        payload = {'number': 'INVALID', 'contract_type': 'individual', 'agent': self.agent.pk,
                   'organization': self.alpha.pk, 'signed_at': self.today.isoformat(), 'start_date': self.today.isoformat(),
                   'end_date': self.today.isoformat(), 'individual_sum': '10000.00'}
        self.assertEqual(self.client.post('/api/contracts/', payload, format='json').status_code, 400)
        category = self.c1.rates.first().category_id
        self.assertEqual(self.client.post('/api/rates/', {'contract': self.i1.pk, 'category': category, 'insured_sum': '100.00'}, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/rates/', {'contract': self.c1.pk, 'category': category, 'insured_sum': '100.00'}, format='json').status_code, 400)
        self.assertEqual(self.client.patch(f'/api/contracts/{self.c1.pk}/', {'end_date': '2000-01-01'}, format='json').status_code, 400)

    def test_invalid_member_and_case(self):
        wrong_rate = self.c2.rates.first()
        self.assertEqual(self.client.post('/api/members/', {'contract': self.c1.pk, 'person': self.person.pk, 'rate': wrong_rate.pk}, format='json').status_code, 400)
        duplicate = self.c1.members.get(person=self.person)
        self.assertEqual(self.client.post('/api/members/', {'contract': self.c1.pk, 'person': self.person.pk, 'rate': duplicate.rate_id}, format='json').status_code, 400)
        data = {'contract': self.c1.pk, 'person': self.person.pk, 'event_date': self.today.isoformat(), 'reason': 'Тест', 'decision': 'approved', 'payout': '1000000.00'}
        self.assertEqual(self.client.post('/api/cases/', data, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/cases/', dict(data, decision='rejected', payout='100.00'), format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/cases/', dict(data, event_date='2000-01-01', payout='100.00'), format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/cases/', dict(data, person=self.i1.person_id, payout='100.00'), format='json').status_code, 400)
        self.assertEqual(self.client.delete(f'/api/members/{duplicate.pk}/').status_code, 409)
        self.assertEqual(self.client.delete(f'/api/agents/{self.agent.pk}/').status_code, 409)

    def test_crud_all_entities(self):
        day = self.today.isoformat()
        def create(path, data):
            response = self.client.post('/api/' + path + '/', data, format='json')
            self.assertEqual(response.status_code, 201, response.data)
            pk = response.data['id']
            self.assertEqual(self.client.get(f'/api/{path}/{pk}/').status_code, 200)
            self.assertEqual(self.client.get(f'/api/{path}/').status_code, 200)
            return pk

        def patch(path, pk, data):
            response = self.client.patch(f'/api/{path}/{pk}/', data, format='json')
            self.assertEqual(response.status_code, 200, response.data)

        org = create('organizations', {'code': 'TEST', 'full_name': 'Test org', 'short_name': 'Test', 'address': 'Address', 'bank_number': '123', 'specialization': 'Industry'})
        patch('organizations', org, {'short_name': 'Changed'})
        person = create('persons', {'full_name': 'Test person', 'age': 40})
        patch('persons', person, {'age': 41})
        category = create('risk-categories', {'name': 'Test category'})
        patch('risk-categories', category, {'name': 'Renamed category'})
        agent = create('agents', {'full_name': 'Test agent', 'passport': 'TEST-PASS', 'phone': '123', 'email': 'agent@example.test'})
        patch('agents', agent, {'phone': '456'})
        employment = create('employment-contracts', {'number': 'EMP-CRUD', 'agent': agent, 'signed_at': day, 'start_date': day})
        patch('employment-contracts', employment, {'end_date': day})
        contract = create('contracts', {'number': 'C-CRUD', 'contract_type': 'collective', 'agent': agent, 'organization': org, 'signed_at': day, 'start_date': day, 'end_date': day})
        patch('contracts', contract, {'number': 'C-UPDATED'})
        rate = create('rates', {'contract': contract, 'category': category, 'insured_sum': '1000.00'})
        patch('rates', rate, {'insured_sum': '2000.00'})
        member = create('members', {'contract': contract, 'person': person, 'rate': rate})
        patch('members', member, {'rate': rate})
        case = create('cases', {'contract': contract, 'person': person, 'event_date': day, 'reason': 'Test', 'decision': 'pending', 'payout': '0.00'})
        patch('cases', case, {'decision': 'approved', 'payout': '100.00'})
        individual = create('contracts', {'number': 'I-CRUD', 'contract_type': 'individual', 'agent': agent, 'person': person, 'signed_at': day, 'start_date': day, 'end_date': day, 'individual_sum': '500.00'})
        patch('contracts', individual, {'individual_sum': '600.00'})
        full = self.client.put(f'/api/persons/{person}/', {'full_name': 'Test person new', 'age': 42}, format='json')
        self.assertEqual(full.status_code, 200)
        for path, pk in [('cases', case), ('members', member), ('rates', rate), ('contracts', contract), ('contracts', individual), ('employment-contracts', employment), ('agents', agent), ('risk-categories', category), ('persons', person), ('organizations', org)]:
            self.assertEqual(self.client.delete(f'/api/{path}/{pk}/').status_code, 204)
            self.assertEqual(self.client.get(f'/api/{path}/{pk}/').status_code, 404)

    def test_contract_cascade(self):
        response = self.client.delete(f'/api/contracts/{self.c1.pk}/')
        self.assertEqual(response.status_code, 204, response.data)
        self.assertFalse(ContractMember.objects.filter(contract_id=self.c1.pk).exists())
        self.assertFalse(ContractRate.objects.filter(contract_id=self.c1.pk).exists())
        self.assertFalse(InsuranceCase.objects.filter(contract_id=self.c1.pk).exists())


class AuthTests(APITestCase):
    def test_registration_token_me_and_logout(self):
        client = APIClient()
        data = {'username': 'new_user', 'email': 'user@example.test', 'password': 'StrongTest!9863'}
        response = client.post('/auth/users/', data, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        token = client.post('/auth/token/login/', {'username': data['username'], 'password': data['password']}, format='json')
        self.assertEqual(token.status_code, 200, token.data)
        client.credentials(HTTP_AUTHORIZATION='Token ' + token.data['auth_token'])
        me = client.get('/auth/users/me/')
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data['username'], 'new_user')
        self.assertEqual(client.get('/api/organizations/').status_code, 200)
        self.assertEqual(client.post('/auth/token/logout/').status_code, 204)
        self.assertEqual(client.get('/auth/users/me/').status_code, 401)
