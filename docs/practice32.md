# Практическая работа 3.2. Представления и сериализаторы DRF

Абулашвили Рамзес, K3339.

У воина может быть одна профессия и несколько навыков. Уровень владения каждым навыком хранится в модели `SkillOfWarrior`. При чтении связанный объект можно вернуть целиком, а при записи достаточно его идентификатора.

После [настройки общей базы практик](practice31.md) запустите сервер из каталога `simple_drf_project` командой `python manage.py runserver 127.0.0.1:8003`. Для примера ниже сначала создайте навык и профессию, затем воина и назначение навыка.

## Эндпоинты

| Метод | Путь | Параметры или тело | Ответ |
| --- | --- | --- | --- |
| GET | `/api/skills/` | — | Массив навыков |
| POST | `/api/skills/` | `title` | Созданный навык, 201 |
| GET | `/api/professions/` | — | Массив профессий |
| POST | `/api/professions/` | `title`, `description` | Созданная профессия, 201 |
| GET | `/api/warriors/` | — | Массив воинов |
| POST | `/api/warriors/` | `name`, `race`, `level`, `profession` | Созданный воин, 201 |
| GET | `/api/skill-assignments/` | — | Массив назначений навыков |
| POST | `/api/skill-assignments/` | `warrior`, `skill`, `level` | Созданное назначение, 201 |
| GET | `/api/warriors/professions/` | — | Воины с вложенными профессиями |
| GET | `/api/warriors/skills/` | — | Воины с ID профессии, вложенными навыками и уровнями |
| GET | `/api/warriors/<id>/` | `id` в пути | Воин с профессией и навыками |
| PUT, PATCH | `/api/warriors/<id>/` | Поля воина | Изменённая запись, 200 |
| DELETE | `/api/warriors/<id>/` | `id` в пути | 204 |

Для поля `race` допустимы `s` (student), `d` (developer) и `t` (teamlead). Поле `profession` содержит идентификатор профессии или `null`.

## Добавление и просмотр навыков

Открыть список и добавить навык можно на странице `http://127.0.0.1:8003/api/skills/`. В форме DRF достаточно заполнить поле `title`. При отправке JSON тело запроса имеет вид `{"title": "Python"}`.

```python
class SkillAPIView(APIView):
    def get_serializer(self, *args, **kwargs):
        return SkillSerializer(*args, **kwargs)

    def get(self, request):
        skills = Skill.objects.order_by("pk")
        return Response(self.get_serializer(skills, many=True).data)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
```

## Список навыков и карточка воина

Запрос `GET /api/warriors/skills/` возвращает для каждого воина поля `id`, `name`, `race`, `level`, `profession` и массив `skills`. В карточке по ID поле `profession` содержит объект профессии, если она назначена.

```python
class WarriorDetailSerializer(WarriorProfessionSerializer):
    skills = SkillLevelSerializer(source="skill_levels", many=True, read_only=True)

    class Meta(WarriorSerializer.Meta):
        fields = [*WarriorSerializer.Meta.fields, "skills"]


class WarriorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related(
        Prefetch("skill_levels", queryset=SkillOfWarrior.objects.select_related("skill"))
    )

    def get_serializer_class(self):
        if self.request.method == "GET":
            return WarriorDetailSerializer
        return WarriorSerializer
```

Для воина с одним навыком запрос `GET /api/warriors/1/` вернул следующий ответ.

```json
{
  "id": 1,
  "name": "Иван",
  "race": "d",
  "level": 5,
  "profession": {
    "id": 1,
    "title": "Программист",
    "description": "Пишет код"
  },
  "skills": [
    {
      "skill": {
        "id": 1,
        "title": "Python"
      },
      "level": 4
    }
  ]
}
```
