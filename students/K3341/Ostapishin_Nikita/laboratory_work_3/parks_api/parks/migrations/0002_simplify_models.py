from django.db import migrations, models


def copy_fields(apps, schema_editor):
    db = schema_editor.connection.alias
    Site = apps.get_model("parks", "Site")
    Species = apps.get_model("parks", "Species")

    for site in Site.objects.using(db).exclude(contract=None).select_related("contract"):
        contract = site.contract
        site.contract_details = (
            f"№{contract.number} от {contract.signed_on:%d.%m.%Y}, {contract.customer}. "
            f"Срок: {contract.starts_on:%d.%m.%Y} – {contract.ends_on:%d.%m.%Y}."
        )
        site.save(using=db, update_fields=["contract_details"])

    for species in Species.objects.using(db).select_related("life_form"):
        species.life_form_name = species.life_form.name
        species.save(using=db, update_fields=["life_form_name"])


class Migration(migrations.Migration):
    dependencies = [("parks", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="site",
            name="contract_details",
            field=models.TextField("Реквизиты договора", blank=True, default=""),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="species",
            name="life_form_name",
            field=models.CharField("Жизненная форма", max_length=100, default=""),
            preserve_default=False,
        ),
        migrations.RunPython(copy_fields),
        migrations.RemoveField(model_name="site", name="contract"),
        migrations.RemoveField(model_name="species", name="life_form"),
        migrations.RenameField(
            model_name="species", old_name="life_form_name", new_name="life_form"
        ),
        migrations.DeleteModel(name="Contract"),
        migrations.DeleteModel(name="LifeForm"),
        migrations.DeleteModel(name="Watering"),
    ]
