"""Собрать дерево сдачи и ZIP без локальных данных и зависимостей."""
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'dist/students/к3339/Andreevskiy_Ivan/laboratory_work_2'
EXCLUDE = shutil.ignore_patterns('.venv', '.env', '.local', '.git', '__pycache__', '*.pyc', '*.sqlite3', 'demo_credentials.txt', '.DS_Store', 'site', 'dist')
PRACTICE = Path('practical_works/simple_django_web_project')
for folder in (DEST, DEST.parent / PRACTICE):
    if folder.exists():
        shutil.rmtree(folder)
DEST.mkdir(parents=True, exist_ok=True)
for name in ['config', 'hotels', 'docs', 'scripts', 'report_theme']:
    shutil.copytree(ROOT / name, DEST / name, dirs_exist_ok=True, ignore=EXCLUDE)
for name in ['manage.py', 'requirements.txt', 'compose.yaml', '.env.example', '.gitignore', 'mkdocs.yml', 'README.md']:
    shutil.copy2(ROOT / name, DEST / name)
shutil.copytree(ROOT.parent / PRACTICE, DEST.parent / PRACTICE, ignore=EXCLUDE)
archive = ROOT / 'dist/andreevskiy_ivan_K3339_lab2.zip'
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as output:
    for folder in (DEST, DEST.parent / PRACTICE):
        for path in sorted(folder.rglob('*')):
            if path.is_file():
                output.write(path, path.relative_to(ROOT / 'dist'))
print(archive)
