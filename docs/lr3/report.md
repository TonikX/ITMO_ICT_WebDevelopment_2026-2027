DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=1
DB_NAME=hotel_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
# для быстрого запуска без PostgreSQL (только для разработки и тестов):
# USE_SQLITE=1
__pycache__/
*.pyc
venv/
.venv/
.env
db.sqlite3
site/
.idea/
.vscode/
#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hotel_project.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
# ЛР3 — Администратор гостиницы (Django + DRF + Djoser + PostgreSQL)

Описание модели, эндпоинтов и запуска — в `docs/laboratory_work_3.md`.

## Добавить страницу в MkDocs

В `mkdocs.yml` репозитория:

```yaml
nav:
  - ...
  - ЛР3. Django REST Framework: laboratory_work_3.md

# нужно только для схемы mermaid (тема material)
markdown_extensions:
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
```
Django>=5.2,<5.3
djangorestframework>=3.15
djoser>=2.3
psycopg2-binary>=2.9
mkdocs>=1.6
python-dotenv