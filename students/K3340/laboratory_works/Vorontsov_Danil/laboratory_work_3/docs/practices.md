# Практические работы

## Практика 3.1. Запросы Django ORM

Практика использует структуру проекта 2.1 с моделями автовладельца, автомобиля, водительского удостоверения и владения. Учебная база отдельная, поэтому запуски не меняют данные ЛР2 и альпинистского клуба.

~~~powershell
python manage.py migrate --settings=practice_3_1.settings
python manage.py practice31 --settings=practice_3_1.settings
~~~

1. Команда создаёт семь автовладельцев и шесть автомобилей. Каждый получает водительское удостоверение и связан с автомобилями через `Ownership`, где записаны даты владения.
2. Фильтры находят Toyota, водителей по имени Олег, удостоверение случайного владельца по ID, владельцев красных машин и владельцев, у которых период владения начался в 2010 году. Для обратных запросов используются `related_name` и `distinct()`.
3. Агрегаты находят самую раннюю дату выдачи удостоверения и самое позднее начало владения Corolla. Также выводятся количества машин по водителям и маркам, а владельцы сортируются по дате выдачи.

Примеры результата: у Toyota две машины, самая ранняя дата выдачи 2007-05-12, последнее начало владения Corolla 2016-01-01. Повторный запуск не создаёт дубликаты.

## Практика 3.2. Сериализация и представления DRF

Запустите основной Django-проект командой `python manage.py runserver`. Учебные маршруты имеют префикс `/practice-3-2/`.

| Методы | Путь | Действие |
| --- | --- | --- |
| GET, POST | `/practice-3-2/skills/` | Просмотр и добавление умений. |
| GET, POST | `/practice-3-2/professions/` | Просмотр и добавление профессий. |
| GET | `/practice-3-2/warriors/` | Все воины с вложенной профессией. |
| POST | `/practice-3-2/warriors/` | Создание воина, профессия и умения передаются по ID. |
| GET | `/practice-3-2/warriors/skills/` | Все воины со своими умениями и их уровнями. |
| GET, PUT, PATCH, DELETE | `/practice-3-2/warriors/{id}/` | Получить полную карточку, изменить или удалить воина по ID. |

Пример сценария в PowerShell. Его можно выполнить один раз на пустой учебной базе.

~~~powershell
$practice = 'http://127.0.0.1:8000/practice-3-2'
$job = Invoke-RestMethod "$practice/professions/" -Method Post -ContentType 'application/json' -Body '{"title":"Tracker"}'
$skill = Invoke-RestMethod "$practice/skills/" -Method Post -ContentType 'application/json' -Body '{"title":"Navigation"}'
$body = @{
    name = 'Irwin'
    race = 'human'
    level = 4
    profession = $job.id
    skills = @(@{ skill = $skill.id; level = 2 })
} | ConvertTo-Json -Depth 4
$warrior = Invoke-RestMethod "$practice/warriors/" -Method Post -ContentType 'application/json' -Body $body
Invoke-RestMethod "$practice/warriors/"
Invoke-RestMethod "$practice/warriors/skills/"
Invoke-RestMethod "$practice/warriors/$($warrior.id)/"
Invoke-RestMethod "$practice/warriors/$($warrior.id)/" -Method Patch -ContentType 'application/json' -Body '{"level":5}'
Invoke-RestMethod "$practice/warriors/$($warrior.id)/" -Method Delete
~~~

Поле `race` принимает `human`, `elf`, `dwarf` или `orc`. В `PATCH` отсутствие `skills` сохраняет прежний список. Если поле передано, оно заменяет список целиком. Пустой массив удаляет умения воина.

Условия практик доступны на страницах [3.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice1/) и [3.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab3/practice2/).
