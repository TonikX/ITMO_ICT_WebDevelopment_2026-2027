from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("clinic_api", "0002_postgres_integrity")]
    # Для баз, где уже была установлена предыдущая версия 0002.
    operations = [
        migrations.RunSQL(
            """
            DROP TRIGGER IF EXISTS lock_lines ON clinic_api_appointmentservice;
            DROP TRIGGER IF EXISTS check_payment ON clinic_api_payment;
            DROP FUNCTION IF EXISTS clinic_lock_lines();
            DROP FUNCTION IF EXISTS clinic_check_payment();
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
