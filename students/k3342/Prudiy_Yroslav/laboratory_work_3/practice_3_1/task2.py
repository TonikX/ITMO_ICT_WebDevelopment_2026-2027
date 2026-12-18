from project_first_app.models import Car, DriverLicense, User


toyotas = Car.objects.filter(brand="Toyota")
print("1. Автомобили Toyota", toyotas)

drivers = User.objects.filter(first_name="Олег").distinct()
print("2. Водители с именем Олег", drivers)

owner_id = (
    User.objects.filter(cars__isnull=False, driver_licenses__isnull=False)
    .order_by("?")
    .values_list("id", flat=True)
    .first()
)
license_obj = DriverLicense.objects.filter(owner_id=owner_id).first()
print("3. ID владельца", owner_id, "Удостоверение", license_obj)

red_car_owners = User.objects.filter(cars__color="красный").distinct()
print("4. Владельцы красных машин", red_car_owners)

owners_2010 = User.objects.filter(ownerships__start_date__year=2010).distinct()
print("5. Начало владения в 2010 году", owners_2010)
