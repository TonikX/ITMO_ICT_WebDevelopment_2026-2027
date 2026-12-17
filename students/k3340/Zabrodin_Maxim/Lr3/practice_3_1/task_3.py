from django.db.models import Count, F, Max, Min

from project_first_app.models import Car, CarOwner, DriverLicense, Ownership

oldest_license = DriverLicense.objects.aggregate(oldest_date=Min("issue_date"))
print("1. Самая ранняя дата выдачи:", oldest_license["oldest_date"])

latest_ownership = Ownership.objects.filter(
    car__brand="Toyota",
    car__model="Camry",
).aggregate(latest_date=Max("start_date"))
print("2. Последняя дата начала владения Camry:", latest_ownership["latest_date"])

owners = CarOwner.objects.annotate(
    car_count=Count("car", distinct=True),
).order_by("last_name", "first_name", "id")

print("\n3. Машин у каждого владельца")
for owner in owners:
    print(owner, owner.car_count)

brands = (
    Car.objects.values("brand")
    .annotate(
        car_count=Count("id"),
    )
    .order_by("brand")
)

print("\n4. Машин по маркам")
for row in brands:
    print(row["brand"], row["car_count"])

owners_by_license = (
    CarOwner.objects.annotate(
        license_date=Min("driverlicense__issue_date"),
    )
    .order_by(F("license_date").asc(nulls_last=True), "id")
    .distinct()
)

print("\n5. Владельцы по дате выдачи удостоверения")
for owner in owners_by_license:
    print(owner, owner.license_date or "без удостоверения")
