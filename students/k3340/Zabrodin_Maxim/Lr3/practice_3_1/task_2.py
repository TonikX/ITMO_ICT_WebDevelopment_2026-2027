from project_first_app.models import Car, CarOwner, DriverLicense

owners = CarOwner.objects.filter(username__startswith="practice31_")

toyotas = Car.objects.filter(brand="Toyota", owners__in=owners).distinct()
print("1. Toyota:", list(toyotas))

olegs = owners.filter(first_name="Олег")
print("2. Водители по имени Олег:", list(olegs))

owner_id = owners.order_by("?").first().id
driver_license = DriverLicense.objects.get(owner_id=owner_id)
print(f"3. Удостоверение владельца с ID {owner_id}:", driver_license)

red_car_owners = owners.filter(car__color="красный").distinct()
print("4. Владельцы красных машин:", list(red_car_owners))

owners_since_2026 = owners.filter(ownerships__start_date__year=2026).distinct()
print("5. Начали владеть машиной в 2026 году:", list(owners_since_2026))
