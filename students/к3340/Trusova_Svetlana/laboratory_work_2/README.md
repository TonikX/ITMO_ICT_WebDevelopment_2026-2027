# Лабораторная работа № 2. Простой сайт на Django

**Трусова Светлана, К3340.** Вариант 2 — «Доска домашних заданий».

| Папка | Содержимое | База PostgreSQL |
|---|---|---|
| `django_project` | Доска домашних заданий, сдача ответов и журнал оценок | `homework_board` |
| `task_2.1` | Базовые модели реестра, карточка владельца и Django-admin | `car_registry_21` |
| `task_2.2` | Связь владельца и автомобиля, формы и операции с автомобилями | `car_registry_22` |
| `task_2.3` | Реестр с расширенным профилем владельца | `car_registry` |

У каждого проекта свой `manage.py`. Файл `.env` и виртуальное окружение общие для всех четырёх проектов.

## Подготовка

В pgAdmin откройте Query Tool для базы `postgres` и выполните команды по одной. Если роль или база уже созданы, используйте существующие. Для запуска одной части достаточно её базы.

```sql
CREATE ROLE web_lab2 LOGIN PASSWORD 'ваш_локальный_пароль';
CREATE DATABASE homework_board OWNER web_lab2;
CREATE DATABASE car_registry_21 OWNER web_lab2;
CREATE DATABASE car_registry_22 OWNER web_lab2;
CREATE DATABASE car_registry OWNER web_lab2;
```

В PowerShell из папки `laboratory_work_2` создайте окружение и заполните `.env`:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Запишите в `.env` пароль PostgreSQL и локальный секрет Django. Если `.env` уже настроен, используйте его и при необходимости добавьте переменные из нового `.env.example`.

## Доска домашних заданий

Из папки `laboratory_work_2`:

```powershell
.\.venv\Scripts\python.exe .\django_project\manage.py migrate
.\.venv\Scripts\python.exe .\django_project\manage.py seed_demo
.\.venv\Scripts\python.exe .\django_project\manage.py createsuperuser
.\.venv\Scripts\python.exe .\django_project\manage.py runserver 127.0.0.1:8000
```

Откройте [доску](http://127.0.0.1:8000/) или [Django-admin](http://127.0.0.1:8000/admin/). При первом запуске `seed_demo` выводит пароли демонстрационных аккаунтов. Чтобы показать весь процесс, зарегистрируйте нового ученика в 9А, сдайте задание и выставьте оценку под `demo_teacher` через Django-admin. Под учеником проверьте оценку в журнале.

## Практики 2.1–2.3

Из папки `laboratory_work_2` запустите нужный этап. Например, для 2.1:

```powershell
$project = '.\task_2.1\manage.py'
.\.venv\Scripts\python.exe $project migrate
.\.venv\Scripts\python.exe $project seed_practice
.\.venv\Scripts\python.exe $project createsuperuser
.\.venv\Scripts\python.exe $project runserver 127.0.0.1:8001
```

Для следующих практик укажите `.\task_2.2\manage.py` или `.\task_2.3\manage.py`. При параллельном запуске используйте разные порты. Под суперпользователем откройте [список владельцев](http://127.0.0.1:8001/practice/owners/) или [Django-admin](http://127.0.0.1:8001/admin/). В практиках 2.2 и 2.3 также доступен [список автомобилей](http://127.0.0.1:8001/practice/cars/). Демонстрационные данные вымышлены.

## Отчёт MkDocs

Из корня репозитория, где лежит `mkdocs.yml`:

```powershell
py -m pip install -r "students/к3340/laboratory_works/Trusova_Svetlana/laboratory_work_2/requirements-docs.txt"
py -m mkdocs build --strict
py -m mkdocs serve -a 127.0.0.1:8100
```

Откройте [отчёт ЛР2](http://127.0.0.1:8100/lr2/report/). Файлы `mkdocs.yml` и `docs/index.md` из архива уже содержат ссылки на ЛР1 и ЛР2. Если в репозитории есть более свежие версии этих файлов, перенесите в них запись ЛР2.
