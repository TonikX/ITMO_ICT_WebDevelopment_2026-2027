import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('exchange_app', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='broker',
            name='user',
            field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='broker', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='broker',
            name='office',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='brokers', to='exchange_app.brokerageoffice'),
        ),
        migrations.AddField(
            model_name='brokerpayment',
            name='deal',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='broker_payment', to='exchange_app.deal'),
        ),
        migrations.AddField(
            model_name='lot',
            name='broker',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='lots', to='exchange_app.broker'),
        ),
        migrations.AddField(
            model_name='deal',
            name='lot',
            field=models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name='deal', to='exchange_app.lot'),
        ),
        migrations.AddField(
            model_name='lotitem',
            name='lot',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='exchange_app.lot'),
        ),
        migrations.AddField(
            model_name='manufacturerpayment',
            name='deal',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='manufacturer_payments', to='exchange_app.deal'),
        ),
        migrations.AddField(
            model_name='manufacturerpayment',
            name='manufacturer',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='payments', to='exchange_app.manufacturer'),
        ),
        migrations.AddField(
            model_name='officecontribution',
            name='broker',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='contributions', to='exchange_app.broker'),
        ),
        migrations.AddField(
            model_name='officecontribution',
            name='office',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='contributions', to='exchange_app.brokerageoffice'),
        ),
        migrations.AddField(
            model_name='product',
            name='manufacturer',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='products', to='exchange_app.manufacturer'),
        ),
        migrations.AddField(
            model_name='product',
            name='unit',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='products', to='exchange_app.measurementunit'),
        ),
        migrations.AddField(
            model_name='lotitem',
            name='product',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='lot_items', to='exchange_app.product'),
        ),
        migrations.AddField(
            model_name='lot',
            name='products',
            field=models.ManyToManyField(related_name='lots', through='exchange_app.LotItem', to='exchange_app.product'),
        ),
        migrations.AddField(
            model_name='product',
            name='type',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='products', to='exchange_app.producttype'),
        ),
        migrations.AddField(
            model_name='lot',
            name='session',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='lots', to='exchange_app.tradingsession'),
        ),
    ]
