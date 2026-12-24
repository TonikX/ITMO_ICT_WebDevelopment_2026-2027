from django.db import migrations


def link_existing_floors(apps, schema_editor):
    database = schema_editor.connection.alias
    floors = apps.get_model("reception", "Floor").objects.using(database)
    for model_name in ("Room", "CleaningShift"):
        records = apps.get_model("reception", model_name).objects.using(database)
        numbers = list(records.order_by().values_list("floor", flat=True).distinct())
        for number in numbers:
            floor, _ = floors.get_or_create(number=number)
            records.filter(floor=number).update(floor_record_id=floor.pk)


def restore_floor_numbers(apps, schema_editor):
    database = schema_editor.connection.alias
    floors = apps.get_model("reception", "Floor").objects.using(database)
    for model_name in ("Room", "CleaningShift"):
        records = apps.get_model("reception", model_name).objects.using(database)
        for floor_id, number in floors.values_list("pk", "number"):
            records.filter(floor_record_id=floor_id).update(floor=number)


class Migration(migrations.Migration):
    dependencies = [("reception", "0002_floor")]

    operations = [migrations.RunPython(link_existing_floors, restore_floor_numbers)]
