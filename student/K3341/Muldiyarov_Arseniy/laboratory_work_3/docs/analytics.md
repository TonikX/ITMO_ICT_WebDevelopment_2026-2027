# Аналитические запросы

Реализация находится в game_library/library_app/views.py.
Для запросов применены Count, Avg, Sum, annotate и values.
Первые три запроса общедоступны, последний требует авторизации.

## Игры по жанрам

GET /api/stats/genres/

```python
Genre.objects.annotate(game_count=Count('games', distinct=True)).values(
    'id', 'name', 'game_count').order_by('-game_count', 'name')
```

Подсчитываются разные игры по обратной M:N связи. Пустой жанр получит 0.

![Количество игр по жанрам](images/lr3_stats_genres.png)

*Количество игр по жанрам.*

## Игры по платформам

GET /api/stats/platforms/

```python
Platform.objects.annotate(game_count=Count('games', distinct=True)).values(
    'id', 'name', 'game_count').order_by('-game_count', 'name')
```

Считает игры через таблицу GamePlatform, включая платформы без игр.

![Количество игр по платформам](images/lr3_stats_platforms.png)

*Количество игр по платформам.*

## Популярность игр

GET /api/stats/popularity/

```python
Game.objects.annotate(
    user_count=Count('releases__library_entries__user', distinct=True),
    average_rating=Avg('releases__library_entries__rating'),
).values('id', 'title', 'user_count', 'average_rating')
```

Если один пользователь добавил игру на двух платформах, он считается один раз.
Средняя оценка рассчитана по записям библиотеки, где rating не NULL.
Если оценок нет, результат average_rating равен null.

![Число пользователей и средняя оценка игр](images/lr3_stats_popularity.png)

*Число пользователей и средняя оценка игр.*

## Личная статистика

GET /api/stats/my/

```python
LibraryEntry.objects.filter(user=request.user).values('status').annotate(
    game_count=Count('id'), total_minutes=Sum('minutes')
).order_by('status')
```

Группировка по статусу аналогична GROUP BY. Суммируется время только текущего
пользователя. Статусы без записей в ответ не включаются.

![Личная статистика по статусам прохождения](images/lr3_stats_my.png)

*Личная статистика по статусам прохождения.*
