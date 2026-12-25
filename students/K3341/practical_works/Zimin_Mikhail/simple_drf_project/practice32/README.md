# Практика 3.2. Django REST Framework

Приложение хранит воинов, их профессии и навыки. Промежуточная модель `SkillOfWarrior` хранит уровень освоения навыка конкретным воином.

## Запуск

Команды применяют миграции к SQLite, загружают двух воинов и запускают локальный сервер. Выполняйте загрузку примера в новой базе.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata warriors_sample
python manage.py runserver
```

## Эндпоинты

| Метод и адрес | Действие |
| --- | --- |
| `GET /api/skills/` | Список навыков. |
| `POST /api/skills/` | Создать навык из `{"title": "Git"}`. |
| `GET /api/warriors/professions/` | Все воины с вложенными данными их профессий. |
| `GET /api/warriors/skills/` | Все воины с вложенными навыками и уровнем освоения каждого. |
| `GET /api/warriors/1/` | Воин с указанным ID, его профессия и навыки. |
| `PUT /api/warriors/1/` | Полное обновление редактируемых полей воина. Поле `profession` принимает ID профессии. |
| `PATCH /api/warriors/1/` | Частичное обновление, например `{"level": 5}`. |
| `DELETE /api/warriors/1/` | Удалить воина и его связи с навыками. |

[Материалы практики 3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/)
