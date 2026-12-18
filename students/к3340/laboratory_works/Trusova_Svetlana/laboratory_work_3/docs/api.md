# Практика 3.2. API воинов

Базовый адрес — http://127.0.0.1:8000. Тела запросов и ответы используют JSON.

| Метод | Путь | Действие |
|---|---|---|
| GET, POST | /api/skills/ | Список и добавление навыков через APIView |
| GET, POST | /api/professions/ | Список и добавление профессий |
| GET, POST | /api/warriors/ | Полный список и создание воина |
| GET | /api/warriors/professions/ | Воины с вложенными профессиями |
| GET | /api/warriors/skills/ | Воины с навыками и уровнями освоения |
| GET | /api/warriors/{id}/ | Карточка воина с обеими связями |
| PUT, PATCH | /api/warriors/{id}/ | Полное или частичное редактирование |
| DELETE | /api/warriors/{id}/ | Удаление воина и его связей с навыками |

## Пример сеанса PowerShell

```powershell
$api = "http://127.0.0.1:8000/api"
$json = "application/json"
$s = Invoke-RestMethod "$api/skills/" -Method Post -ContentType $json -Body '{"title":"SQL"}'
$p = Invoke-RestMethod "$api/professions/" -Method Post -ContentType $json -Body '{"title":"Analyst","description":"Data analysis"}'
$data = @{ name="Anna"; race="s"; level=1; profession_id=$p.id; skills=@(@{skill_id=$s.id;level=5}) } | ConvertTo-Json -Depth 5
$w = Invoke-RestMethod "$api/warriors/" -Method Post -ContentType $json -Body $data
$url = "$api/warriors/$($w.id)/"
Invoke-RestMethod "$api/warriors/professions/"
Invoke-RestMethod "$api/warriors/skills/"
Invoke-RestMethod $url | ConvertTo-Json -Depth 5
Invoke-RestMethod $url -Method Patch -ContentType $json -Body '{"level":2}'
Invoke-RestMethod $url -Method Delete
```

## Модель и сериализация

Профессия связана с несколькими воинами. Поле profession_id необязательно.
Значения race — s (студент), d (разработчик), t (тимлид).
SkillOfWarrior хранит уровень навыка для уникальной пары воин–навык.
При чтении select_related загружает профессию, prefetch_related загружает связи и навыки для всего списка.

WarriorSerializer проверяет вложенные записи и сохраняет их в одной транзакции.
Если skills пропущено, прежние навыки сохраняются. Переданный список заменяет набор целиком, пустой список удаляет связи.
Уровни неотрицательны. Повтор навыка, неизвестный идентификатор или неполная запись дают 400.
Успешное чтение и изменение возвращают 200, создание — 201, удаление — 204. Для отсутствующего воина возвращается 404.
