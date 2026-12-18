# Лабораторная работа №1. Работа с сокетами

## Цель работы

Изучить принципы клиент-серверного взаимодействия с использованием сокетов.

## Задание 1. Обмен сообщениями по UDP

Реализован обмен сообщениями «Hello, server» и «Hello, client» по UDP.

**Код:** [сервер](task_1/server.py), [клиент](task_1/client.py).

![Сервер](../docs/laboratory_work_1/images/task_1_server.webp)

![Клиент](../docs/laboratory_work_1/images/task_1_client.webp)

## Задание 2. Вычисления через TCP

Вариант №2 — решение квадратного уравнения. Сервер вычисляет действительные корни по коэффициентам, полученным от клиента.

**Код:** [сервер](task_2/server.py), [клиент](task_2/client.py).

![Сервер](../docs/laboratory_work_1/images/task_2_server.webp)

![Клиент](../docs/laboratory_work_1/images/task_2_client.webp)

## Задание 3. Раздача HTML-страницы по HTTP

Сервер возвращает содержимое `index.html` в виде HTTP-ответа.

**Код:** [сервер](task_3/server.py), [HTML](task_3/index.html).

![HTTP-запросы](../docs/laboratory_work_1/images/task_3_server.webp)

![Страница в браузере](../docs/laboratory_work_1/images/task_3_browser.webp)

## Задание 4. Многопользовательский чат

Реализован TCP-чат с использованием `threading`, идентификацией пользователей и выходом по команде `/exit`.

**Код:** [сервер](task_4/server.py), [клиент](task_4/client.py).

![Сервер](../docs/laboratory_work_1/images/task_4_server.webp)

![Клиент](../docs/laboratory_work_1/images/task_4_client.webp)

## Задание 5. Веб-сервер GET/POST

POST добавляет оценку, GET возвращает журнал. Оценки группируются по дисциплинам и сохраняются в JSON.

**Код:** [сервер](task_5/server.py).

![GET и POST запросы](../docs/laboratory_work_1/images/task_5_server.webp)

![Журнал оценок](../docs/laboratory_work_1/images/task_5_browser.webp)

## Вывод

Освоена работа с сокетами по протоколам UDP и TCP, многопоточность и обработка HTTP-запросов.
