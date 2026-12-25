from django.db import migrations


def add_missing_keepers(apps, schema_editor):
    db = schema_editor.connection.alias
    Animal = apps.get_model("zoo", "Animal")
    Employee = apps.get_model("zoo", "Employee")
    Assignment = apps.get_model("zoo", "AnimalEmployee")
    keeper = Employee.objects.using(db).filter(
        personnel_number="З-01", full_name="Лев Соколов", role="keeper",
    ).first()
    if keeper is None:
        return
    for number, name in [
        ("A-003", "Рыжик"), ("A-004", "Рассвет"), ("A-005", "Серебро"),
        ("A-006", "Мята"), ("A-008", "Ветер"),
    ]:
        animal = Animal.objects.using(db).filter(number=number, name=name).first()
        if animal is None:
            continue
        keepers = animal.employees.using(db).filter(role="keeper")
        if list(keepers.values_list("personnel_number", flat=True)) == ["З-02"]:
            Assignment.objects.using(db).get_or_create(animal=animal, employee=keeper)


class Migration(migrations.Migration):
    dependencies = [("zoo", "0001_initial")]
    operations = [migrations.RunPython(add_missing_keepers, migrations.RunPython.noop)]
