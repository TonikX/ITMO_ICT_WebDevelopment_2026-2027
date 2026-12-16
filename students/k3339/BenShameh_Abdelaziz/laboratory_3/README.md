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
