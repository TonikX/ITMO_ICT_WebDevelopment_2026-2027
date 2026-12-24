# API

Базовый адрес — `http://127.0.0.1:8000/war/`.

| HTTP | Путь относительно базового адреса | Действие |
| --- | --- | --- |
| GET | `warriors/` | Список воинов через `APIView` |
| POST | `profession/create/` | Создание профессии из объекта `{"profession": {"title": "...", "description": "..."}}` |
| GET, POST | `skills/` | Список навыков и создание из объекта `{"title": "..."}` |
| GET | `warriors/list/` | Список воинов через `ListAPIView` |
| POST | `profession/generic_create/` | Создание профессии из объекта `{"title": "...", "description": "..."}` |
| GET | `warriors/with-professions/` | Воины с вложенными профессиями |
| GET | `warriors/with-skills/` | Воины с навыками и уровнем владения каждым навыком |
| GET | `warriors/<id>/` | Воин с профессией и навыками |
| PUT, PATCH | `warriors/<id>/edit/` | Изменение имени, расы, уровня и профессии |
| DELETE | `warriors/<id>/delete/` | Удаление воина |

В запросе редактирования `profession` принимает ID профессии или `null`. Коды поля `race` — `s` для student, `d` для developer и `t` для teamlead.
