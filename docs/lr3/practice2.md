# Практика 3.2 — Django REST Framework

Востров Илья Анатольевич, К3339. Модели: Warrior, Profession, Skill, SkillOfWarrior. Профессия — связь 1:M, навыки — M:N с уровнем владения.

## Запуск

```bash
python -m pip install -r requirements.txt
python manage.py makemigrations warriors
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 8002
```

Откройте браузер по адресу `http://127.0.0.1:8002/skills/`. Для практики доступ открыт (без Djoser), как в методичке. Можно выполнять запросы через интерфейс DRF или curl.

## Задание 1 — APIView

| Метод | URL | Действие |
|---|---|---|
| GET | `/skills/` | Все навыки |
| POST | `/skills/` | Создать навык, тело `{"title":"Git"}` |

## Задание 2 — generic-классы

| Метод | URL | Действие |
|---|---|---|
| GET | `/warriors/professions/` | Все воины с вложенными профессиями |
| GET | `/warriors/skills/` | Все воины с вложенными навыками и уровнями |
| GET | `/warriors/1/` | Воин по ID, профессия и навыки |
| PATCH | `/warriors/1/` | Изменить, например `{"level":15}` |
| PUT | `/warriors/1/` | Заменить поля, например `{"name":"Алексей","race":"s","level":15,"profession":1}` |
| DELETE | `/warriors/1/` | Удалить воина |

Дополнительные методы для наполнения: GET/POST `/professions/`, GET/POST `/assignments/` и POST `/warriors/create/`. Тела соответственно `{"title":"Тест","description":"Описание"}`, `{"warrior":1,"skill":2,"level":10}`, `{"name":"Новый","race":"s","level":5,"profession":1}`. Если связь уже существует, укажите другую пару.

`SkillAPIView` самостоятельно обрабатывает GET и POST. Generic-классы предоставляют стандартные операции. Вложенные сериализаторы выводят полные данные связанных объектов, а сериализатор записи принимает ID профессии. `select_related` и `prefetch_related` заранее загружают связи.

Ожидается три воина и два навыка после seed. Проверку можно запустить командой `python manage.py test`. Синтаксис проверен; фактический запуск Django в среде подготовки не выполнен.

## Подготовка окружения

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Команды запуска выполняются из папки соответствующей практики. Используется SQLite.

## Код представлений

```python
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Skill, Profession, Warrior, SkillOfWarrior
from .serializers import (SkillSerializer, ProfessionSerializer, WarriorProfessionSerializer,
    WarriorSkillsSerializer, WarriorDetailSerializer, WarriorWriteSerializer, AssignmentWriteSerializer)

# Задание 1: APIView — получение и создание навыков.
class SkillAPIView(APIView):
    def get(self, request):
        return Response(SkillSerializer(Skill.objects.all(), many=True).data)
    def post(self, request):
        serializer = SkillSerializer(data=request.data.get('skill', request.data))
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

# Задание 2: generic-классы.
class WarriorProfessions(generics.ListAPIView):
    queryset = Warrior.objects.select_related('profession')
    serializer_class = WarriorProfessionSerializer

class WarriorSkills(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related('assignments__skill')
    serializer_class = WarriorSkillsSerializer

class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related('profession').prefetch_related('assignments__skill')
    def get_serializer_class(self):
        if self.request.method in ['PUT','PATCH']:
            return WarriorWriteSerializer
        return WarriorDetailSerializer

class WarriorCreate(generics.CreateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorWriteSerializer

class ProfessionList(generics.ListCreateAPIView):
    queryset = Profession.objects.all()
    serializer_class = ProfessionSerializer

class AssignmentList(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.all()
    serializer_class = AssignmentWriteSerializer
```

## Примеры запросов

```bash
curl http://127.0.0.1:8002/warriors/professions/
curl -X POST http://127.0.0.1:8002/skills/ \
  -H "Content-Type: application/json" -d '{"title":"Git"}'
```

Пример структуры ответа POST (201, ID условный):

```json
{"id": 3, "title": "Git"}
```

## Вывод

Реализованы обработчики GET/POST на APIView, вложенная сериализация связей, операции чтения, изменения и удаления на generic-классах.

[Методичка практики 3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/).
