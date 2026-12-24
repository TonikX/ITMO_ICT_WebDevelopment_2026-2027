from django.contrib.postgres.operations import BtreeGistExtension
from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("clinic_api", "0001_initial")]
    operations = [
        BtreeGistExtension(),
        migrations.RunSQL(
            """ALTER TABLE clinic_api_employmentcontract ADD CONSTRAINT no_contract_overlap
               EXCLUDE USING gist (doctor_id WITH =, daterange(starts_on, ends_on, '[]') WITH &&)""",
            "ALTER TABLE clinic_api_employmentcontract DROP CONSTRAINT no_contract_overlap",
        ),
    ]
