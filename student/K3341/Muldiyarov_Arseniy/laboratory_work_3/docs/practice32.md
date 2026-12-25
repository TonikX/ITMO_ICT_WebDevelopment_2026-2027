# Практическая работа 3.2

Приложение warriors_app: воин может иметь профессию и несколько навыков.
Промежуточная модель SkillOfWarrior хранит уровень освоения каждого навыка.

| Метод | URL | Назначение |
|---|---|---|
| GET, POST | /api/skills/ | Навыки |
| GET, POST | /api/professions/ | Профессии |
| GET, POST | /api/warriors/ | Воины |
| GET | /api/warriors/professions/ | Воины и вложенные профессии |
| GET | /api/warriors/skills/ | Воины и вложенные навыки с уровнями |
| GET, PUT, PATCH, DELETE | /api/warriors/1/ | Один воин |
| GET, POST | /api/skill-links/ | Назначение навыков |
| GET, PUT, PATCH, DELETE | /api/skill-links/1/ | Изменение связи |

SkillListCreate наследует ListCreateAPIView. В WarriorListCreate явно
реализованы методы get и post через APIView. ModelSerializer проверяет входные
данные и преобразует модель в JSON. Вложенные сериализаторы используются
для GET, а при редактировании профессия передаётся по ID. Уровень навыка
изменяется отдельным запросом к таблице связей.

Пример POST /api/skills/:

```json
{"title": "JavaScript"}
```

![Добавление навыка через POST](images/p32_skill_post.png)

*Добавление навыка через POST.*

![Список воинов с вложенными профессиями](images/p32_professions.png)

*Список воинов с вложенными профессиями.*

![Список воинов с навыками и уровнями](images/p32_skills.png)

*Список воинов с навыками и уровнями.*

![Детальная информация о воине](images/p32_warrior_detail.png)

*Детальная информация о воине.*

Пример PATCH /api/warriors/1/:

```json
{"level": 15}
```

При заполнении базы командой seed_demo создаются три воина, две профессии
и три навыка. Проверка: python manage.py test. Пять тестов покрывают создание,
вложенные GET, полное и частичное обновление, удаление и повторное добавление навыка.
