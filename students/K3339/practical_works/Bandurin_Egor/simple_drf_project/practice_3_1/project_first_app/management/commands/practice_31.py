from django.core.management.base import BaseCommand

from ... import queries
from ...data import create_data
from ...models import Car, DriverLicense, Ownership


class Command(BaseCommand):
    help = "Заполняет учебную базу и выполняет запросы практики 3.1."

    def handle(self, *args, **options):
        write = self.stdout.write
        create_data()
        write("1. Владельцы и удостоверения")
        for document in DriverLicense.objects.select_related("owner").order_by("owner_id"):
            owner = document.owner
            write(f"{owner.pk}. {owner}, {owner.birth_date} | {document} | {document.issue_date}")

        write("\nАвтомобили")
        for car in Car.objects.all():
            write(f"{car}, {car.color}")

        write("\nПериоды владения")
        for period in Ownership.objects.select_related("owner", "car").order_by("car_id", "start_date"):
            end = period.end_date or "по настоящее время"
            write(f"{period.car} | {period.owner} | {period.start_date} | {end}")

        write("\n2. Фильтрация")
        write("2.1. Toyota")
        for car in queries.toyotas():
            write(str(car))
        write("2.2. Водители с именем Олег")
        for owner in queries.drivers_named_oleg():
            write(str(owner))
        owner_id, document = queries.random_license()
        write(f"2.3. Случайный владелец, ID {owner_id}")
        write(f"{document!r}, выдано {document.issue_date}")
        write("2.4. Владельцы красных автомобилей")
        for owner in queries.red_car_owners():
            write(str(owner))
        write("2.5. Начало владения в 2010 году")
        for owner in queries.owners_started_in_2010():
            write(str(owner))

        write("\n3. Агрегация, группировка и сортировка")
        write(f"3.1. Самая ранняя дата выдачи удостоверения | {queries.oldest_license_date()}")
        dates = queries.corolla_dates()
        write(f"3.2. Corolla. Последнее начало владения | {dates['last_start']}")
        write(f"Последнее завершение владения | {dates['last_end']}")
        write("3.3. Число разных автомобилей каждого владельца")
        for owner in queries.cars_per_driver():
            write(f"{owner} | {owner.car_count}")
        write("3.4. Число автомобилей по маркам")
        for row in queries.cars_per_brand():
            write(f"{row['brand']} | {row['car_count']}")
        write("3.5. Владельцы по дате выдачи удостоверения")
        for owner in queries.drivers_by_issue_date():
            write(f"{owner.issued} | {owner}")
