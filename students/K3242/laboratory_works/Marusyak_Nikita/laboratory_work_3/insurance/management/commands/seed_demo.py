from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from insurance.models import Organization, Person, RiskCategory, Agent, EmploymentContract, InsuranceContract, ContractRate, ContractMember, InsuranceCase
from practice_32.models import Profession, Skill, Warrior, SkillOfWarrior


class Command(BaseCommand):
    help = 'Заполнение БД учебными данными для демонстрации всех запросов.'

    @transaction.atomic
    def handle(self, *args, **options):
        if Organization.objects.filter(code='DEMO-001').exists():
            self.stdout.write('Демонстрационные данные уже загружены.')
            return
        today = timezone.localdate()
        past = today - timedelta(days=60)
        future = today + timedelta(days=90)
        orgs = [Organization.objects.create(code=f'DEMO-{i:03d}', full_name=name, short_name=short,
                    address=f'Учебный адрес {i}', bank_number=f'DEMOBANK{i}', specialization=spec)
                for i, (name, short, spec) in enumerate([
                    ('Медицинский центр «Альфа»', 'Альфа', 'Медицина'),
                    ('Транспортная компания «Бета»', 'Бета', 'Транспорт'),
                    ('Учебный центр «Гамма»', 'Гамма', 'Образование'),
                    ('Компания «Дельта»', 'Дельта', 'Производство')], 1)]
        people = [Person.objects.create(full_name=name, age=age) for name, age in [
            ('Иванов Иван Иванович', 30), ('Петрова Анна Сергеевна', 28), ('Сидоров Пётр Олегович', 42),
            ('Кузнецова Мария Ильинична', 35), ('Волков Алексей Павлович', 50), ('Смирнова Елена Андреевна', 24)]]
        categories = [RiskCategory.objects.get_or_create(name=name)[0] for name in ('Первая', 'Вторая', 'Высшая')]
        agents = [Agent.objects.create(full_name=name, passport=f'DEMO-PASS-{i}', phone=f'DEMO-PHONE-{i}', email=f'agent{i}@example.test')
                  for i, name in enumerate(['Орлов Андрей Петрович', 'Лебедева Ольга Ивановна', 'Морозов Дмитрий Сергеевич', 'Белов Игорь Павлович'], 1)]
        for i, agent in enumerate(agents, 1):
            EmploymentContract.objects.create(number=f'DEMO-EMP-{i}', agent=agent, signed_at=past-timedelta(days=365),
                                              start_date=past-timedelta(days=365), end_date=today-timedelta(days=10) if i == 3 else None)

        def collective(number, agent, org, members, start=past, end=future):
            contract = InsuranceContract.objects.create(number=number, contract_type='collective', agent=agent,
                organization=org, signed_at=start, start_date=start, end_date=end)
            rates = [ContractRate.objects.create(contract=contract, category=cat, insured_sum=Decimal(amount))
                     for cat, amount in zip(categories, ('100000.00', '150000.00', '200000.00'))]
            for person, risk in members:
                ContractMember.objects.create(contract=contract, person=person, rate=rates[risk])
            return contract

        def individual(number, agent, person, amount):
            return InsuranceContract.objects.create(number=number, contract_type='individual', agent=agent,
                person=person, signed_at=past, start_date=past, end_date=future, individual_sum=Decimal(amount))

        c1 = collective('DEMO-C1', agents[0], orgs[0], [(people[0], 0), (people[1], 1), (people[2], 0)])
        c2 = collective('DEMO-C2', agents[0], orgs[1], [(people[0], 1), (people[3], 2)])
        collective('DEMO-C3', agents[1], orgs[2], [(people[4], 0), (people[5], 2)])
        collective('DEMO-C4', agents[0], orgs[3], [(people[0], 0)], start=past-timedelta(days=365), end=today-timedelta(days=1))
        i1 = individual('DEMO-I1', agents[0], people[4], '120000.00')
        individual('DEMO-I2', agents[1], people[3], '90000.00')
        individual('DEMO-I3', agents[2], people[5], '80000.00')
        for contract, person, decision, payout in [(c1, people[0], 'approved', '25000.00'),
                (c1, people[1], 'rejected', '0.00'), (c2, people[3], 'pending', '0.00'),
                (i1, people[4], 'approved', '12000.00')]:
            InsuranceCase.objects.create(contract=contract, person=person, event_date=today-timedelta(days=5),
                reason='Учебный страховой случай', decision=decision, payout=Decimal(payout))

        profession = Profession.objects.create(title='Программист', description='Разработка приложений')
        skill1 = Skill.objects.create(title='Python')
        skill2 = Skill.objects.create(title='SQL')
        warrior = Warrior.objects.create(name='Алексей', race='d', level=20, profession=profession)
        SkillOfWarrior.objects.create(warrior=warrior, skill=skill1, level=15)
        SkillOfWarrior.objects.create(warrior=warrior, skill=skill2, level=10)
        self.stdout.write(self.style.SUCCESS('Созданы организации, люди, агенты, договоры, страховые случаи и данные практики 3.2.'))
        self.stdout.write(f'ID Альфы: {orgs[0].pk}; ID Иванова: {people[0].pk}; ID агента Орлова: {agents[0].pk}; ID договора C1: {c1.pk}')
