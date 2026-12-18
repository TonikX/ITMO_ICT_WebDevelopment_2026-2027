from django.db.models import Count, F, Max, Min

from project_first_app.models import Car, DriverLicense, Ownership, User


oldest = DriverLicense.objects.aggregate(first_issue=Min("issue_date"))
print("1. Первое удостоверение выдано:", oldest["first_issue"])

latest = Ownership.objects.filter(car__model="Civic").aggregate(
    last_start=Max("start_date")
)
print("2. Последнее начало владения Civic:", latest["last_start"])

drivers = (
    User.objects.filter(driver_licenses__isnull=False)
    .annotate(car_count=Count("cars", distinct=True))
    .order_by("id")
)
print("3. Количество машин у каждого водителя:")
for driver in drivers:
    print(driver, driver.car_count)

brands = Car.objects.values("brand").annotate(car_count=Count("id")).order_by("brand")
print("4. Количество машин каждой марки:")
for row in brands:
    print(row["brand"], row["car_count"])

owners = (
    User.objects.filter(cars__isnull=False)
    .annotate(first_issue=Min("driver_licenses__issue_date"))
    .order_by(F("first_issue").asc(nulls_last=True), "id")
    .distinct()
)
print("5. Владельцы по дате выдачи первого удостоверения:")
for owner in owners:
    print(owner, owner.first_issue or "нет удостоверения")
