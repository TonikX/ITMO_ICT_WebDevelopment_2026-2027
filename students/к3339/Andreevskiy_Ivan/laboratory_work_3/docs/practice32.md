# Практика 3.2. Django REST Framework

В приложении `warriors` модели Warrior, Profession и Skill описывают воинов, профессии и навыки. Промежуточная модель SkillOfWarrior хранит уровень освоения навыка.

## Подготовка данных

```bash
python manage.py seed_warriors
```

Создаются профессия «Разработчик», навыки Python, Django ORM и REST API и три воина с разным числом навыков. Повторный запуск не дублирует записи.

## APIView

В `warriors/views.py` SkillAPIView реализует обязательное задание на добавление и просмотр навыков:

```python
class SkillAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"skills": SkillSerializer(Skill.objects.order_by("id"), many=True).data})

    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
```

ProfessionCreateAPIView демонстрирует создание профессии через APIView. Generic-версия доступна через ProfessionListCreateView.

## Эндпоинты

Все URL имеют префикс `/practice/3-2/`.

| Метод | URL | Назначение |
| --- | --- | --- |
| GET, POST | skills/ | Просмотр и добавление навыков через APIView |
| POST | professions/create/ | Создание профессии через APIView |
| GET, POST | professions/ | Просмотр и создание профессий через generic-класс |
| GET, POST | warriors/ | Полный список и создание воинов |
| GET | warriors/professions/ | Все воины с вложенной профессией |
| GET | warriors/skills/ | Все воины с навыками и уровнями освоения |
| GET | warriors/{id}/ | Воин по id с профессией и навыками |
| PUT, PATCH | warriors/{id}/ | Изменение воина |
| DELETE | warriors/{id}/ | Удаление воина |

Списки generic-классов имеют пагинацию: `count`, `next`, `previous`, `results`. Навыки из APIView возвращаются в `skills`. При создании HTTP 201, при удалении — 204, при неверных данных — 400, при неизвестном id — 404.

## Сериализация

WarriorSerializer возвращает профессию через ProfessionSerializer, навыки через SkillSerializer и записи промежуточной таблицы через MasterySerializer. `race_display` использует `get_race_display`.

Для записи используются `profession_id` и `skill_ids`, для чтения — вложенные `profession` и `skill`. Обновление M:N через `.set(..., through_defaults={"level": 0})` создаёт ассоциативные записи; уровень освоения сохраняется для навыков, оставшихся в списке. Подробные уровни возвращаются в `masteries`.

`select_related("profession")` получает профессию соединением таблиц; `prefetch_related("skill", "masteries__skill")` загружает M:N без запроса для каждого воина. «В одном запросе» в задании означает один HTTP-запрос клиента с полным JSON; M:N предзагружается дополнительными SQL-запросами к БД.

## Примеры

```bash
curl http://127.0.0.1:8003/practice/3-2/warriors/professions/
curl http://127.0.0.1:8003/practice/3-2/warriors/skills/
curl -X POST http://127.0.0.1:8003/practice/3-2/skills/ \
  -H 'Content-Type: application/json' -d '{"title":"SQL"}'
curl -X POST http://127.0.0.1:8003/practice/3-2/warriors/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"Новый воин","race":"d","level":5,"profession_id":1,"skill_ids":[1,2]}'
curl -X PATCH http://127.0.0.1:8003/practice/3-2/warriors/1/ \
  -H 'Content-Type: application/json' -d '{"level":20}'
```

Идентификаторы относятся к свежей учебной БД. API практики открыт для локальных упражнений.

## Применение в лабораторной

Приёмы перенесены в `hotels`: ModelSerializer, вложенные сериализаторы, проверка входных данных и QuerySet с предзагрузкой. Полный CRUD сгруппирован в ModelViewSet, нестандартные операции администратора — отдельные actions и APIView. Запросы ORM из практики 3.1 используются в аналитике и отчётности.
