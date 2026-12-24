# REST API библиотеки видеоигр

Основные файлы: library_app/models.py, serializers.py, views.py и urls.py
в директории game_library. Router создаёт маршруты для ViewSet.

## Каталог

| URL | Объект |
|---|---|
| /api/studios/ | Студии |
| /api/genres/ | Жанры |
| /api/platforms/ | Платформы |
| /api/games/ | Игры |
| /api/game-genres/ | Связь игры с жанром |
| /api/game-platforms/ | Выпуски игр на платформах |

Для каждого маршрута доступны GET и POST, а для адреса с добавленным ID
(например /api/games/1/) — GET, PUT, PATCH и DELETE.
Чтение открыто, изменять каталог может только пользователь с is_staff.

![Каталог видеоигр](images/lr3_games.png)

*Каталог видеоигр.*

Пример создания игры через POST /api/games/:

```json
{"title": "Forest Steps", "studio": 1, "description": "Приключенческая игра"}
```

Пример добавления жанра (POST /api/game-genres/):

```json
{"game": 1, "genre": 1}
```

Пример выпуска (POST /api/game-platforms/):

```json
{"game": 1, "platform": 1, "release_date": "2025-03-01"}
```

ID берутся из GET-запросов к соответствующим таблицам.
Если такая связь уже существует, сервер вернёт 400.
ProtectedError при удалении используемого объекта преобразуется в 409.

## Вложенные GET-запросы

| URL | Связь |
|---|---|
| /api/studios/1/games/ | Один ко многим: студия и её игры |
| /api/games/1/details/ | Многие ко многим: игра, жанры и выпуски на платформах |

![Вложенный ответ: студия и её игры](images/lr3_studio_games.png)

*Вложенный ответ: студия и её игры.*

![Вложенный ответ: игра, жанры и выпуски на платформах](images/lr3_game_detail.png)

*Вложенный ответ: игра, жанры и выпуски на платформах.*

В StudioGamesSerializer вложен GameSerializer с many=True.
В GameDetailSerializer используются GenreSerializer и ReleaseSerializer.
Последний отдаёт название платформы, ID выпуска и дату выпуска.

```python
class StudioGamesSerializer(StudioSerializer):
    games = GameSerializer(many=True, read_only=True)

    class Meta(StudioSerializer.Meta):
        fields = StudioSerializer.Meta.fields + ['games']
```

Вложенные объекты доступны только на чтение. Чтобы изменить связи,
используются отдельные эндпоинты game-genres и game-platforms.

## Личная библиотека

| Метод | URL | Действие |
|---|---|---|
| GET | /api/library/ | Свои записи |
| POST | /api/library/ | Добавить выпуск игры |
| GET | /api/library/1/ | Просмотреть запись |
| PUT | /api/library/1/ | Полное обновление |
| PATCH | /api/library/1/ | Частичное обновление |
| DELETE | /api/library/1/ | Удалить запись |

![Личная библиотека текущего пользователя](images/lr3_library.png)

*Личная библиотека текущего пользователя.*

Пример POST (выбрать ещё не добавленный выпуск):

```json
{"game_platform": 2, "status": "playing", "minutes": 60, "rating": 8}
```

Пример PATCH:

```json
{"minutes": 150, "rating": 9}
```

При переводе в completed необходимо передать completed_on в формате YYYY-MM-DD
(не раньше даты added_on). При возврате в другой статус передать completed_on: null.

Пользователь не задаёт владельца записи: perform_create получает request.user.
get_queryset фильтрует записи по этому же пользователю. Поэтому чужой объект
недоступен даже при знании его ID: возвращается 404.

```python
def get_queryset(self):
    return LibraryEntry.objects.filter(user=self.request.user).select_related(
        'game_platform__game', 'game_platform__platform'
    ).order_by('id')

def perform_create(self, serializer):
    serializer.save(user=self.request.user)
```

## Коды ответов

200 — успешное чтение или обновление, 201 — создание, 204 — удаление,
400 — ошибка валидации, 401 — необходима авторизация, 403 — недостаточно прав,
404 — объект не найден, 409 — конфликт при удалении связанного объекта.
