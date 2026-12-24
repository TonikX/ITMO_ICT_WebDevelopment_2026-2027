# Практика 3.1
Код скрипта: 
```python
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "racing_site.settings")
django.setup()

from django.db.models import Count, Max
from datetime import datetime
from races.models import User, Auto, Race, Registration

print("Создание объектов")
users_data = [
    {"username": "alex_racer", "first_name": "Алексей", "last_name": "Петров", "racer_class": "pro", "driving_experience": 10},
    {"username": "anna_speed", "first_name": "Анна", "last_name": "Сидорова", "racer_class": "am", "driving_experience": 5},
    {"username": "ivan_drift", "first_name": "Иван", "last_name": "Иванов", "racer_class": "junior", "driving_experience": 2},
    {"username": "max_power", "first_name": "Максим", "last_name": "Мощный", "racer_class": "pro", "driving_experience": 12},
    {"username": "alex_drive", "first_name": "Алексей", "last_name": "Водичкин", "racer_class": "am", "driving_experience": 4},
    {"username": "olga_fast", "first_name": "Ольга", "last_name": "Быстрая", "racer_class": "junior", "driving_experience": 1},
]
created_users = []
for u_data in users_data:
    user, created = User.objects.get_or_create(**u_data)
    created_users.append(user)

autos_data = [
    {"state": "А111АА", "make": "Toyota", "model": "Supra", "color": "Красный", "owner": created_users[0]},
    {"state": "Б222ББ", "make": "Nissan", "model": "Skyline", "color": "Синий", "owner": created_users[1]},
    {"state": "В333ВВ", "make": "Toyota", "model": "AE86", "color": "Белый", "owner": created_users[2]},
    {"state": "Г444ГГ", "make": "BMW", "model": "M3", "color": "Красный", "owner": created_users[0]},
    {"state": "Д555ДД", "make": "Mazda", "model": "RX-7", "color": "Черный", "owner": created_users[4]},
    {"state": "Е666ЕЕ", "make": "Toyota", "model": "Camry", "color": "Серый", "owner": created_users[0]},
]
for a_data in autos_data:
    Auto.objects.get_or_create(**a_data)

print("Данные созданы!")

# запросы
print("\nЗапросы")

toyotas = Auto.objects.filter(make="Toyota")
print("1. Машины Toyota:")
for t in toyotas: print("   -", t)

alexs = User.objects.filter(first_name="Алексей")
print("2. Водители с именем Алексей:")
for a in alexs: print("   -", a)

random_user = User.objects.first()
if random_user:
    print("3. Получение регистраций на гонки случайного владельца:")
    print(f"   Владелец: {random_user.username}, ID: {random_user.id}")
    registrations = Registration.objects.filter(user_id=random_user.id)
    print("   Регистрации на гонки:")
    for r in registrations: print("   -", r)

red_car_owners = User.objects.filter(autos__color__in=("Красный", "Red")).distinct()
print("4. Водители красных машин:")
for owner in red_car_owners: print("   -", owner.username)

current_year = datetime.now().year
target_year = 2020
experience = current_year - target_year
owner_2020 = User.objects.filter(driving_experience__gte=experience)
print(f"5. Владельцы, чей год владения машиной начинается с {target_year}:\n")
for o in owner_2020: print("   - ", o.username)

# запросы на агрегацию
print("\nЗапросы на агрегацию")

print("1. Самый большой стаж вождения:")
oldest_reg = User.objects.aggregate(Max("driving_experience"))
print("   -", oldest_reg)

print("2. Самая поздняя дата гонки:")
latest_race = Race.objects.aggregate(Max("date"))
print("   -", latest_race)

print("3. Количество машин для каждого водителя:")
cars_per_user = User.objects.annotate(num_cars=Count("autos"))
for u in cars_per_user:
    print(f"   - {u.username}: {u.num_cars} машин(ы)")

print("4. Количество машин каждой марки:")
cars_per_make = Auto.objects.values("make").annotate(count=Count("id"))
for c in cars_per_make:
    print(f"   - {c['make']}: {c['count']} шт.")

print("5. Автовладельцы, отсортированные по стажу вождения:")
sorted_owners = User.objects.order_by("driving_experience").distinct()
for owner in sorted_owners: print(f"   - {owner.username}, стаж: {owner.driving_experience}")
```

Вывод:
```text
Создание объектов
Данные созданы!

Запросы:
1. Машины Toyota:
   - Toyota Supra (А111АА)
   - Toyota AE86 (В333ВВ)
   - Toyota Camry (Е666ЕЕ)
2. Водители с именем Алексей:
   - Алексей Петров
   - Алексей Водичкин
3. Получение регистраций на гонки случайного владельца:
   Владелец: anxi, ID: 3
   Регистрации на гонки:
   - Anxi Ax → Гран-при Монако (2025-05-25)
   - Anxi Ax → Гран-при Италии (2025-09-07)
   - Anxi Ax → Гран-при Японии (2025-10-12)
   - Anxi Ax → СуперГонка (2026-10-07)
   - Anxi Ax → Гонка (2026-12-12)
   - Anxi Ax → Race (2026-10-21)
4. Водители красных машин:
   - alex_racer
   - lexi
5. Владельцы, чей год владения машиной начинается с 2020:
   -  anxi
   -  lexi
   -  alex_racer
   -  max_power

Запросы на агрегацию
1. Самый большой стаж вождения:
   - {'driving_experience__max': 130}
2. Самая поздняя дата гонки:
   - {'date__max': datetime.date(2026, 12, 12)}
3. Количество машин для каждого водителя:
   - AnxiSecongAc: 1 машин(ы)
   - alex: 1 машин(ы)
   - alex_drive: 1 машин(ы)
   - alex_racer: 3 машин(ы)
   - anna_speed: 1 машин(ы)
   - anxi: 2 машин(ы)
   - ivan_drift: 1 машин(ы)
   - lexi: 1 машин(ы)
   - max_power: 0 машин(ы)
   - olga_fast: 0 машин(ы)
4. Количество машин каждой марки:
   - BMW: 2 шт.
   - Bentley: 1 шт.
   - Ferrari: 1 шт.
   - Mazda: 1 шт.
   - Mercedes: 1 шт.
   - Nissan: 1 шт.
   - Red Bull: 1 шт.
   - Toyota: 3 шт.
5. Автовладельцы, отсортированные по стажу вождения:
   - olga_fast, стаж: 1
   - ivan_drift, стаж: 2
   - alex, стаж: 3
   - alex_drive, стаж: 4
   - AnxiSecongAc, стаж: 5
   - anna_speed, стаж: 5
   - anxi, стаж: 10
   - alex_racer, стаж: 10
   - max_power, стаж: 12
   - lexi, стаж: 130
```

# Практика 3.2
Реализованно базовое API и эндпоинты  
Модели:
```python
from django.db import models


class Warrior(models.Model):
    race_types = (('s', 'student'), ('d', 'developer'), ('t', 'teamlead'))
    race = models.CharField(max_length=1, choices=race_types, verbose_name='Расса')
    name = models.CharField(max_length=120, verbose_name='Имя')
    level = models.IntegerField(verbose_name='Уровень', default=0)
    skill = models.ManyToManyField('Skill', verbose_name='Умения', through='SkillOfWarrior', related_name='warrior_skils')
    profession = models.ForeignKey('Profession', on_delete=models.CASCADE, verbose_name='Профессия', blank=True, null=True)


class Profession(models.Model):
    title = models.CharField(max_length=120, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')


class Skill(models.Model):
    title = models.CharField(max_length=120, verbose_name='Наименование')
    def __str__(self): return self.title


class SkillOfWarrior(models.Model):
    skill = models.ForeignKey('Skill', verbose_name='Умение', on_delete=models.CASCADE)
    warrior = models.ForeignKey('Warrior', verbose_name='Воин', on_delete=models.CASCADE)
    level = models.IntegerField(verbose_name='Уровень освоения умения')
```
Сериализаторы:
```python
from rest_framework import serializers
from .models import Warrior, Profession, Skill


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = "__all__"


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = "__all__"


class WarriorNestedSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()
    skill = SkillSerializer(many=True)

    class Meta:
        model = Warrior
        fields = "__all__"
```
Views:
```python
from rest_framework import generics
from .models import Warrior, Skill
from .serializers import WarriorSerializer, SkillSerializer, WarriorNestedSerializer


# 1. Вывод полной информации о всех воинах и их профессиях и скилах
class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorNestedSerializer


# 2. Вывод полной информации о воине (по id)
class WarriorDetailAPIView(generics.RetrieveAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorNestedSerializer


# 3. Удаление воина по id
class WarriorDestroyAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


# 4. Редактирование информации о воине
class WarriorUpdateAPIView(generics.UpdateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


# 5. CRUD для скилов
class SkillListCreateAPIView(generics.ListCreateAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class SkillRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
```
Urls:
```python
from django.urls import path
from .views import *

urlpatterns = [
    path('warriors/', WarriorListAPIView.as_view()),
    path('warriors/<int:pk>/', WarriorDetailAPIView.as_view()),
    path('warriors/<int:pk>/delete/', WarriorDestroyAPIView.as_view()),
    path('warriors/<int:pk>/update/', WarriorUpdateAPIView.as_view()),
    path('skills/', SkillListCreateAPIView.as_view()),
    path('skills/<int:pk>/', SkillRetrieveUpdateDestroyAPIView.as_view()),
]
```
