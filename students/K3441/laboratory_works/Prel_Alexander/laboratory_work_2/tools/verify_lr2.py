"""Проверить ЛР2 на PostgreSQL и записать протокол."""

from verify_django import verify


if __name__ == "__main__":
    raise SystemExit(
        verify(
            2,
            "Проверяются практики, бронирования, роли и страницы гостиниц.",
            "Сценарий и снимки из браузера приведены в [отчёте](report.md#browser).",
        )
    )
