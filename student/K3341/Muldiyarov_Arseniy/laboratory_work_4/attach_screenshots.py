from pathlib import Path

root = Path(__file__).resolve().parent
docs = root / 'docs'
images = {
    'practice42_hi': 'Приветствие (практика 4.2)',
    'practice42_warriors': 'Список воинов (практика 4.2)',
    'cors': 'Заголовки CORS',
    'catalog': 'Каталог игр',
    'game': 'Карточка игры',
    'studio': 'Страница студии',
    'register': 'Регистрация',
    'login': 'Вход',
    'library': 'Личная библиотека',
    'edit': 'Изменение записи',
    'stats': 'Статистика',
    'profile': 'Профиль',
    'manage': 'Управление каталогом',
}
missing = [f'{name}.png' for name in images if not (docs / 'screenshots' / f'{name}.png').is_file()]
if missing:
    raise SystemExit('Не найдены: ' + ', '.join(missing))

lines = ['# Скриншоты', '']
for name, title in images.items():
    lines.extend([f'## {title}', '', f'![{title}](screenshots/{name}.png)', ''])
(docs / 'screenshots.md').write_text('\n'.join(lines), encoding='utf-8')
config = root / 'mkdocs.yml'
content = config.read_text(encoding='utf-8')
if 'screenshots.md' not in content:
    config.write_text(content.rstrip() + '\n  - Скриншоты: screenshots.md\n', encoding='utf-8')
print('Страница скриншотов готова.')
