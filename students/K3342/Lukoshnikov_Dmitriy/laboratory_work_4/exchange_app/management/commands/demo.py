from datetime import date
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from exchange_app.models import BrokerageOffice, Broker, TradingSession, Manufacturer, ProductType, Product, MeasurementUnit, Lot, LotItem
from exchange_app.services import create_deal, create_contribution, pay_contribution

class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        if User.objects.exists() or TradingSession.objects.exists():
            return
        User.objects.create_superuser(username='admin', password='Market2026!', email='admin@example.com', first_name='Дмитрий', last_name='Лукошников', role='admin')
        User.objects.create_user(username='student', password='Market2026!', email='student@example.com')
        north = BrokerageOffice.objects.create(name='Северная биржа', address='Санкт-Петербург, Невский пр., 18')
        center = BrokerageOffice.objects.create(name='Торговый центр', address='Москва, ул. Садовая, 12')
        names = ['Иванов Иван Иванович', 'Петров Александр Сергеевич', 'Сидоров Максим Андреевич', 'Орлова Анна Павловна']
        brokers = [Broker.objects.create(full_name=name, office=north if i < 2 else center, monthly_fee=5000 if i < 2 else 4500) for i, name in enumerate(names)]
        for broker in brokers:
            contribution = create_contribution(broker, date(2026, 11, 1))
            if broker != brokers[-1]:
                pay_contribution(contribution, date(2026, 11, 28))
        firms = [('АгроСевер', 'Санкт-Петербург'), ('Русское зерно', 'Воронеж'), ('Южный агрокомплекс', 'Краснодар')]
        manufacturers = [Manufacturer.objects.create(name=name, inn=str(7800001000 + i), address=city) for i, (name, city) in enumerate(firms)]
        kg = MeasurementUnit.objects.create(name='Килограмм', symbol='кг')
        liter = MeasurementUnit.objects.create(name='Литр', symbol='л')
        types = [ProductType.objects.create(name=name, description=description) for name, description in [('Пшеница', 'Продовольственная'), ('Сахар', 'Сахар-песок'), ('Мука', 'Пшеничная'), ('Масло', 'Подсолнечное')]]
        products = []
        for i, (kind, firm, month, days) in enumerate([(0, 0, 9, 365), (0, 1, 10, 365), (1, 1, 8, 730), (2, 0, 1, 180), (3, 2, 10, 365), (2, 2, 10, 180)], 1):
            product = Product.objects.create(code=f'P{i:03}', name=types[kind].name, type=types[kind], manufacturer=manufacturers[firm], unit=liter if kind == 3 else kg, produced_on=date(2026, month, 1), shelf_life_days=days)
            products.append(product)
        dates = [date(2026, 11, 5), date(2026, 11, 15), date(2026, 11, 25), date(2026, 12, 1)]
        sessions = [TradingSession.objects.create(session_number=f'T{i:03}', trading_on=day, status='open' if i == 4 else 'closed') for i, day in enumerate(dates, 1)]
        rows = [
            (0, [(1, 1500, 24), (3, 1000, 51)]),
            (1, [(2, 1000, 32), (3, 400, 50)]),
            (1, [(4, 600, 70), (3, 600, 100)]),
            (3, [(5, 2000, 150), (6, 1500, '21.67')]),
            (0, [(1, 2000, 30), (3, 1000, 60)]),
            (2, [(2, 1500, 32), (4, 300, 70), (5, 500, '95.99')]),
            (0, [(1, 1000, 30), (2, 1000, '32.50')]),
            (3, [(5, 700, 110), (6, 200, 39)])
        ]
        for i, (broker, items) in enumerate(rows, 1):
            session = sessions[(i - 1) // 2]
            lot = Lot.objects.create(lot_number=f'L{i:03}', broker=brokers[broker], prepayment=i % 2 == 0, session=session)
            for product, quantity, price in items:
                LotItem.objects.create(lot=lot, product=products[product - 1], quantity=quantity, unit_price=price)
            if i <= 6:
                create_deal(lot, f'D{i:03}', session.trading_on, date(2026, 11, [7, 9, 17, 18, 27, 28][i - 1]))
