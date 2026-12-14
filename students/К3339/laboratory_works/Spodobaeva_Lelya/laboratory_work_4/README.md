# Лабораторная работа №4. Библиотека

Вариант №2. Клиент использует API и PostgreSQL из ЛР3. Готовы вход, регистрация, личный кабинет и главная страница со статистикой из API. В личном кабинете можно изменить почту, логин и пароль. Подключены разделы книг и авторов, экземпляров, читателей, залов и выдач. Поиск и фильтры работают по данным из API. В разделе аналитики доступны пять запросов ЛР3. Отчёт показывает ежедневные показатели и записи читателей по залам и библиотеке за выбранный месяц. По умолчанию открывается предыдущий календарный месяц. Список маршрутов и параметров приведён в [справочнике API](API.md).

[Отчёт ЛР4](https://lalalalalalalalalalalalalata-del.github.io/ITMO_ICT_WebDevelopment_2026-2027/lr4/report/).

## Запуск Django

Запустите сервер ЛР3 из корня репозитория. Команда учитывает учебное расположение ЛР3 и расположение сервера в локальной ветке `lab4`.

```bash
lr4_backend_dir="students/К3339/laboratory_works/Spodobaeva_Lelya/laboratory_work_3"
if [ ! -f "$lr4_backend_dir/manage.py" ]; then
  lr4_backend_dir="students/К3339/Spodobaeva_Lelya/laboratory_work_3"
fi
cd "$lr4_backend_dir"
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Настройте подключение к PostgreSQL в локальном `.env` по примеру `.env.example` из ЛР3. Если файла ещё нет, создать его с новым ключом можно так:

```bash
if [ ! -f .env ]; then
  (
    umask 077
    {
      printf 'DJANGO_SECRET_KEY='
      python -c 'from secrets import token_urlsafe; print(token_urlsafe(48))'
      sed '/^DJANGO_SECRET_KEY=/d' .env.example
    } > .env
  )
fi
```

Запустите сервер PostgreSQL. Укажите в `.env` существующую локальную базу библиотеки и её роль. Для новой установки подготовьте отдельную базу и выполните `python manage.py migrate`.

```bash
python manage.py check
python manage.py runserver 127.0.0.1:8003
```

Для входа нужен пользователь Django. Обычная регистрация создаёт аккаунт без доступа к ресурсам библиотеки. Доступ сотрудника определяется флагом `is_staff`.

## Запуск Vue

Запустите клиент во втором терминале из корня репозитория.

```bash
cd students/К3339/laboratory_works/Spodobaeva_Lelya/laboratory_work_4
cp -n .env.example .env
npm ci
npm run dev
```

Откройте [http://127.0.0.1:5173/](http://127.0.0.1:5173/). Для Vite требуется Node.js 20.19+ или 22.12+. Адрес API меняется через `VITE_API_BASE_URL` в локальном `.env`. Переменные `VITE_` доступны в браузере.

Django разрешает CORS для `http://localhost:5173` и `http://127.0.0.1:5173` на путях `/api/` и `/auth/`. Axios передаёт токен в заголовке `Authorization`. Токен хранится в sessionStorage и сохраняется при перезагрузке той же вкладки. Кнопка «Выйти» отзывает токен на сервере и удаляет его из вкладки. Статистика доступна сотрудникам.

## Проверки

```bash
# В каталоге ЛР3
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test

# В каталоге ЛР4
npm run build
```

Django создаёт отдельную тестовую базу и удаляет её после прогона. Для запуска тестов роли PostgreSQL требуется право `CREATEDB`.
