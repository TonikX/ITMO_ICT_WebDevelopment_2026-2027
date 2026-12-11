from django.db import migrations


def assign_old_results_to_first_heat(apps, schema_editor):
    RaceResult = apps.get_model('racing', 'RaceResult')
    Heat = apps.get_model('racing', 'Heat')

    db_alias = schema_editor.connection.alias

    race_ids = (
        RaceResult.objects.using(db_alias)
        .filter(heat__isnull=True)
        .values_list('registration__race_id', flat=True)
        .distinct()
    )

    for race_id in race_ids:
        heat, created = Heat.objects.using(db_alias).get_or_create(
            race_id=race_id,
            number=1,
            defaults={'description': 'Первый заезд'}
        )

        RaceResult.objects.using(db_alias).filter(
            registration__race_id=race_id,
            heat__isnull=True
        ).update(heat_id=heat.id)


class Migration(migrations.Migration):

    dependencies = [
        ('racing', '0004_alter_raceresult_registration_heat_raceresult_heat_and_more'),
    ]

    operations = [
        migrations.RunPython(
            assign_old_results_to_first_heat,
            migrations.RunPython.noop
        ),
    ]