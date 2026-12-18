# Практические работы 3.1 и 3.2

Трусова Светлана, К3340. В одном учебном проекте работают два независимых приложения.
Модели автомобилей перенесены из практики 2.1. API воинов служит примером работы DRF.
[Проект колледжа](design.md) пока находится на согласовании.

## Запуск в PowerShell

В каталоге laboratory_work_3 создайте окружение Python 3.10.
Для PostgreSQL используйте отдельную пустую базу practice3, созданную заранее.
Укажите пользователя с правом создавать тестовую базу. Пароль вводится через приглашение.

```powershell
py -3.10 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:PGUSER = "postgres"
$env:PGDATABASE = "practice3"
$env:PGPASSWORD = (Get-Credential -UserName $env:PGUSER -Message "PostgreSQL").GetNetworkCredential().Password
& $py manage.py migrate
& $py manage.py practice31
& $py manage.py test
& $py manage.py runserver 127.0.0.1:8000
```

По умолчанию сервер БД доступен по 127.0.0.1 на порту 5432. Для другого адреса задайте PGHOST и PGPORT.
Для автономной проверки без сервера PostgreSQL перед миграциями выполните `$env:USE_SQLITE="1"`.
Для возврата к PostgreSQL установите значение 0.

Откройте [список воинов](http://127.0.0.1:8000/api/warriors/).
Изначально он пуст. Заполните его по [примеру запросов](api.md).
API практики открыт для локальной демонстрации. Не публикуйте сервер в сети.

## Документация

После остановки сервера сочетанием Ctrl+C выполните
`& $py -m mkdocs serve -a 127.0.0.1:8001` и откройте http://127.0.0.1:8001/.
Для проверки ссылок и сборки выполните `& $py -m mkdocs build --strict`.
