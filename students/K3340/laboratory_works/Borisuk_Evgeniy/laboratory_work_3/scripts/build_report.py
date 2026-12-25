"""Assemble lab and practice documentation for one GitHub Pages site."""

import shutil
from pathlib import Path


def main() -> None:
    """Copy only authored docs into an ignored, reproducible build directory."""
    lab = Path(__file__).resolve().parents[1]
    repo = lab.parents[4]
    practice = lab.parents[2] / "practical_works/Borisuk_Evgeniy/simple_drf_project"
    output = repo / ".lab3-report"
    marker = output / ".generated-by-build-report"
    if output.exists():
        if not marker.is_file():
            raise RuntimeError("Каталог .lab3-report уже существует без метки генератора.")
        shutil.rmtree(output)
    output.mkdir()
    marker.touch()
    docs = output / "docs"
    shutil.copytree(lab / "docs", docs / "lab3")
    shutil.copytree(lab.parent / "laboratory_work_4/docs", docs / "lab4")
    shutil.copytree(practice / "docs", docs / "practices")
    (docs / "index.md").write_text(
        "# Веб-программирование — лабораторные работы №3 и №4\n\n"
        "Борисюк Евгений, группа K3340.\n\n"
        "- [Бильярдный клуб: отчёт и модель](lab3/index.md).\n"
        "- [ЛР4. Клиент клуба](lab4/index.md).\n"
        "- [REST API](lab3/api.md).\n"
        "- [Практики 3.1–3.2](practices/index.md).\n"
        "\n",
        encoding="utf-8",
    )
    print("Документация собрана в .lab3-report/docs; публикация не выполнялась.")


if __name__ == "__main__":
    main()
