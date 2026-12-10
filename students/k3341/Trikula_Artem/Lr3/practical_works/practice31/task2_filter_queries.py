from .task1_create_objects import show


def run_filters(owners, owner_rows, car_rows, licenses):
    show("B1. Toyota", list(car_rows.filter(brand="Toyota")))
    show("B2. Олег", list(owner_rows.filter(first_name="Олег")))
    license = licenses.get(owner_id=owners[1].pk)
    show("B3. Удостоверение по ID владельца", repr(license))
    show(
        "B4. Владельцы красных машин",
        list(owner_rows.filter(cars__color="красный").distinct()),
    )
    show(
        "B5. Начало владения в 2010 году",
        list(owner_rows.filter(ownerships__start_date__year=2010).distinct()),
    )
