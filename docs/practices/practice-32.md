# Практическая работа 3.2. Воины

Бандурин Егор Сергеевич, K3339.

В `warriors_app` воин может иметь профессию и несколько навыков. Уровень навыка хранится в промежуточной таблице. Например, у Анны уровень Python равен 8, у Олега он равен 6.

API доступен по адресу `http://127.0.0.1:8002`. В браузере запросы можно выполнять через интерфейс Django REST Framework.

## Модели

| Модель | Назначение |
| --- | --- |
| `Warrior` | Имя, раса, общий уровень и необязательная ссылка на профессию |
| `Profession` | Название и описание профессии |
| `Skill` | Уникальное название навыка |
| `SkillOfWarrior` | Пара из воина и навыка с индивидуальным уровнем владения |

Поле `Warrior.skills` задаёт связь многие ко многим через `SkillOfWarrior`. Пара `warrior, skill` уникальна.

## Задание 3.2.4. Добавление и просмотр навыков

```python
class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.order_by("pk")
        return Response(SkillSerializer(skills, many=True).data)

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
```

После заполнения базы `GET /war/skills/` возвращает три навыка.

```json
[
  {"id": 1, "title": "Python"},
  {"id": 2, "title": "SQL"},
  {"id": 3, "title": "Git"}
]
```

Для создания навыка выполняется `POST /war/skills/` с телом `{"title": "Django"}`. Первый запрос в учебной базе возвращает `201 Created` и `{"id": 4, "title": "Django"}`. Повторная отправка того же названия и пустая строка дают `400 Bad Request`.

## Задания 3.2.5 и 3.2.6. Вложенные данные и изменение воинов

### Списки воинов

| GET-запрос | Содержание ответа |
| --- | --- |
| `/war/warriors/professions/` | Сведения о каждом воине и вложенная карточка профессии |
| `/war/warriors/skills/` | Сведения о каждом воине, ID профессии, навыки и их уровни |
| `/war/warriors/` | Полные карточки с профессиями и навыками |

Для списка с профессиями Django выполняет один SQL-запрос, для списка с навыками два.

```python
abilities = Prefetch("abilities", queryset=SkillOfWarrior.objects.select_related("skill"))
warriors = Warrior.objects.order_by("pk")
with_professions = warriors.select_related("profession")
with_skills = warriors.prefetch_related(abilities)
```

Метод `select_related` присоединяет профессию по внешнему ключу. Метод `prefetch_related` загружает связи с навыками для всего списка сразу.

### Карточка по ID

Запрос `GET /war/warriors/1/` возвращает данные Анны.

```json
{
  "id": 1,
  "name": "Анна",
  "race": "d",
  "race_name": "Разработчик",
  "level": 12,
  "profession": {
    "id": 1,
    "title": "Бэкенд-разработчик",
    "description": "Разработка API"
  },
  "skills": [
    {"id": 1, "title": "Python", "level": 8},
    {"id": 3, "title": "Git", "level": 5}
  ]
}
```

### Создание и редактирование

`GET /war/professions/` выводит справочник. Для добавления профессии используется `POST /war/professions/` с полями `title` и `description`. Создание воина через `POST /war/warriors/` возвращает `201` и карточку с присвоенным ID.

```json
{
  "name": "Павел",
  "race": "s",
  "level": 2,
  "profession_id": 2,
  "skills": [{"skill": 2, "level": 4}]
}
```

Поле `race` принимает коды `s` (студент), `d` (разработчик) и `t` (тимлид). Для полного редактирования используется `PUT /war/warriors/{id}/`. Для изменения отдельных полей достаточно `PATCH`. Например, `PATCH /war/warriors/1/` с телом `{"level": 13}` повышает уровень Анны и сохраняет имеющиеся навыки.

При передаче `skills` новый список целиком заменяет старый. Пустой список снимает все навыки. Сериализатор отклоняет повторные ID, отсутствующие навыки и отрицательные уровни с кодом `400`. Транзакция сохраняет изменения карточки и навыков вместе.

### Удаление

`DELETE /war/warriors/{id}/` удаляет одну карточку и возвращает `204 No Content`. Последующий запрос к удалённой карточке даёт `404 Not Found`. За чтение, обновление и удаление отвечает `RetrieveUpdateDestroyAPIView`.
