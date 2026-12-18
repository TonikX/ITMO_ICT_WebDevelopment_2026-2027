from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Profession',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=120)),
                ('description', models.TextField()),
            ],
        ),
        migrations.CreateModel(
            name='Skill',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=120)),
            ],
        ),
        migrations.CreateModel(
            name='Warrior',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('race', models.CharField(max_length=1, choices=[('s', 'student'), ('d', 'developer'), ('t', 'teamlead')])),
                ('name', models.CharField(max_length=120)),
                ('level', models.IntegerField(default=0)),
                ('profession', models.ForeignKey('practice_32.profession', on_delete=models.CASCADE, related_name='warriors', blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='SkillOfWarrior',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('skill', models.ForeignKey('practice_32.skill', on_delete=models.CASCADE, related_name='warrior_skills')),
                ('warrior', models.ForeignKey('practice_32.warrior', on_delete=models.CASCADE, related_name='warrior_skills')),
                ('level', models.IntegerField()),
            ],
        ),
        migrations.AddField(model_name='warrior', name='skill', field=models.ManyToManyField('practice_32.skill', through='practice_32.skillofwarrior', related_name='warriors')),
        migrations.AddConstraint(model_name='skillofwarrior', constraint=models.UniqueConstraint(fields=['skill', 'warrior'], name='practice_unique_warrior_skill')),
    ]
