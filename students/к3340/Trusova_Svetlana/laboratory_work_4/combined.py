"""Сборка общего отчёта из локальных материалов без изменения старого сайта."""
from pathlib import Path
import re
import sys
import shutil
import subprocess
from tempfile import TemporaryDirectory
import yaml

root = Path(__file__).resolve().parent
student = root.parent
previous = student.parents[2] / "site" if len(student.parents) >= 3 else None
lr3 = student / "laboratory_work_3" / "docs"
if not previous or not lr3.is_dir() or not all(
    (previous / k / "report" / "index.html").is_file() for k in ("lr1", "lr2")
):
    sys.exit("Поместите laboratory_work_4 рядом с laboratory_work_3. Нужен прежний site в корне форка.")

with TemporaryDirectory() as work:
    tmp = Path(work)
    pages = tmp / "docs"
    pages.mkdir()
    cfg = yaml.safe_load((root / "mkdocs.yml").read_text(encoding="utf-8"))
    cfg["site_dir"] = str(root / "combined-site")
    cfg["hooks"] = [str(root / "screenshots.py")]
    nav = [{"Главная": "index.md"}]
    home = ["# Веб-программирование", "Светлана Трусова · К3340"]
    for lab, title in [("lr1", "ЛР1. Работа с сокетами"), ("lr2", "ЛР2. Простой сайт на Django")]:
        # В рабочей копии ранние отчёты доступны в собранном виде.
        source = previous / lab
        html = (source / "report" / "index.html").read_text(encoding="utf-8")
        article = re.search(r"<article[^>]*>(.*?)</article>", html, re.S)
        if not article:
            sys.exit(f"Нет текста отчёта {lab} в старом сайте.")
        shutil.copytree(source / "images", pages / lab / "images")
        body = '<div class="previous-report">\n' + article.group(1).strip() + '\n</div>'
        (pages / lab / "report.md").write_text(body, encoding="utf-8")
        nav.append({title:lab + "/report.md"})
        home.append(f"- [{title}]({lab}/report.md)")
    for lab, title, source, items in [
        ("lr3", "ЛР3. Django REST Framework", lr3,
         [("О работе","index"),("Модель","design"),("API","endpoints"),("Аналитика","analytics"),
          ("Практики","practice"),("ORM","orm"),("Сериализаторы","api")]),
        ("lr4", "ЛР4. Клиент на Vue.js", root / "docs",
         [("О работе","index"),("Интерфейсы","interfaces"),("Клиент и API","api"),
          ("Практики","practice"),("Запуск","demo")]),
    ]:
        shutil.copytree(source, pages / lab)
        nav.append({title:[{label:f"{lab}/{slug}.md"} for label, slug in items]})
        home.append(f"- [{title}]({lab}/index.md)")
    (pages / "index.md").write_text("\n\n".join(home), encoding="utf-8")
    cfg["nav"] = nav
    (tmp / "mkdocs.yml").write_text(yaml.safe_dump(cfg,allow_unicode=True,sort_keys=False),encoding="utf-8")
    subprocess.run([sys.executable, "-m", "mkdocs", "build"], cwd=tmp, check=True)
print(root / "combined-site")
