# Практическая работа 3.1: ORM-запросы

Здесь лежит один Python-скрипт с данными и ORM-запросами. Он подключает Django-настройки, модели и SQLite-базу уже существующего проекта практики 2.1 в соседней папке `simple_django_web_project/django_project_suslikova`. Копия проекта и отдельная база в этой папке не нужны.

Из корня репозитория запустите:

```bash
cd students/K3340/Suslikova_Veronika/practical_works/simple_drf_project
source ../simple_django_web_project/tutorial-env/bin/activate
python practice1_requests.py
```

Скрипт добавляет шесть владельцев, шесть автомобилей, каждому владельцу назначает удостоверение и от одного до двух автомобилей. Связи создаются через `Ownership`, чтобы заполнить даты владения. Затем он печатает созданные объекты, результаты фильтрации и запросы с `aggregate()`, `annotate()`, `Count`, `Min`, `Max` и `distinct()`.

Повторный запуск не создаёт дубликаты. Запросы выполняются по базе данных проекта практики 2.1; если его база ещё не мигрирована, сначала выполните `migrate` в том проекте.

Модели уже содержат обратные связи `Ownership.owner.related_name="ownerships"` и `DriverLicense.owner.related_name="driver_licenses"`, поэтому для этих запросов менять модели и создавать новые миграции не требуется.

## Warriors DRF API

В этой же папке создан отдельный Django-проект `warriors_project` с приложением `warriors_app`. DRF установлен в `simple_django_web_project/tutorial-env`. Если настраиваете окружение заново, установите его после активации:

```bash
python -m pip install djangorestframework
```

Для миграций, создания администратора и запуска API:

```bash
cd students/K3340/Suslikova_Veronika/practical_works/simple_drf_project
source ../simple_django_web_project/tutorial-env/bin/activate
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

В Django Admin (`/admin/`) можно создать профессии, навыки и воинов; навыки воина задаются через его строки владения навыком. Эндпоинты доступны в Browsable API:

| Метод | URL | Действие |
| --- | --- | --- |
| GET | `/war/warriors/professions/` | Список воинов с вложенной профессией |
| GET | `/war/warriors/skills/` | Список воинов с навыками и уровнем владения каждым |
| GET | `/war/warriors/<id>/` | Воин по ID, профессия и навыки |
| PUT / PATCH | `/war/warriors/<id>/` | Полное / частичное обновление полей воина |
| DELETE | `/war/warriors/<id>/` | Удаление воина |

Тело PUT принимает поля `name`, `race`, `level` и `profession` (ID профессии или `null`). Текущие эндпоинты чтения используют `select_related`/`prefetch_related`, чтобы включать связанные записи в ответ без отдельного запроса API на каждую связь.
