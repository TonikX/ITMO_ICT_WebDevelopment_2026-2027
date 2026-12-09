# Лабораторная работа 2

Прель Александр, К3441. Сайт бронирования гостиничных номеров и практики 2.1–2.3. Используются Python 3.9/3.10, PostgreSQL 16 с ICU и Django 3.2.

Из корня репозитория перейдите в каталог работы.

```bash
cd students/K3441/laboratory_works/Prel_Alexander/laboratory_work_2
python3.9 -m venv .venv-lr2
.venv-lr2/bin/python -m pip install -r requirements.txt
python3 tools/lr2.py setup
python3 tools/lr2.py start
# Проверки из второго терминала
python3 tools/verify_lr2.py
```

[Отчёт](docs/report.md) · [Руководство](docs/guide.md) · [Результаты проверки](docs/evidence.md).

Для локальной сборки документации установите MkDocs 1.6.1 и выполните `python3 -m mkdocs build --strict` в каталоге работы.
