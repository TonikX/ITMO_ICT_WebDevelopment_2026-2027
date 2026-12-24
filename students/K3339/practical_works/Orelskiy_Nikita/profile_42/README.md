# Сервер преподавателя для практики 4.2

Этот профиль подключает два маршрута [example_2310](https://github.com/TonikX/ITMO_ICT_WebDevelopment_Examples/tree/1f83dc4f04e9d5c49c959995c498420ecd984e89/example_2310) по [методичке 4.2](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/practice2/). Я использовал исходные модели, миграции, сериализатор и представления преподавателя. Файл `practice_settings.py` создает базу `practice.sqlite3` в отдельной копии примера. Для входящих запросов от Vite разрешены `localhost:5173` и `127.0.0.1:5173`. Этот профиль предназначен только для локального запуска.

## Первый терминал

Команды выполняются из папки `students/K3339/practical_works/Orelskiy_Nikita` на macOS. Нужны Git и uv. Для отдельной копии примера я создаю временный каталог за пределами проекта. Путь появится в терминале после первой команды.

```bash
example_dir=$(mktemp -d)
printf '%s\n' "$example_dir"
git clone --depth=1 --filter=blob:none --sparse https://github.com/TonikX/ITMO_ICT_WebDevelopment_Examples.git "$example_dir/examples"
git -C "$example_dir/examples" sparse-checkout set example_2310
cp profile_42/practice_settings.py profile_42/practice_urls.py profile_42/pyproject.toml "$example_dir/examples/example_2310/"
cd "$example_dir/examples/example_2310"
uv sync --python 3.12
uv run manage.py migrate --settings=practice_settings
uv run manage.py runserver 127.0.0.1:8000 --settings=practice_settings
```

Команда `git clone` загружает текущую версию репозитория. Проверку я провел на коммите `1f83dc4f04e9d5c49c959995c498420ecd984e89` с Python 3.12.12 и Django 5.2.20. При повторном запуске в готовой папке `example_2310` достаточно выполнить последнюю команду.

## Второй терминал

Из папки `vue-project` выполните `npm ci` и `npm run dev`. Откройте [первый компонент](http://127.0.0.1:5173/hi), затем [список воинов](http://127.0.0.1:5173/warriors). В новой базе список пуст. Введите имя «Анна», выберите «Студент» и нажмите «Создать». На вкладке Network браузера видны запросы POST со статусом 201 и GET со статусом 200. После обновления списка строка останется.

Для остановки используйте Ctrl+C в обоих терминалах. Если пример преподавателя уже недоступен, после установки зависимостей можно запустить [проект `simple_drf_project` из практики 3.2](https://github.com/NikitaOrela/ITMO_ICT_WebDevelopment_2026-2027/tree/lab3/students/K3339/practical_works/Orelskiy_Nikita/simple_drf_project). Оба сервера используют порт 8000, поэтому запускайте их по очереди.
