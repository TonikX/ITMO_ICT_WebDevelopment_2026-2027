# Лабораторная работа №1. Работа с сокетами

## Цель работы

Изучить принципы клиент-серверного взаимодействия с использованием сокетов.

## Задание 1. Обмен сообщениями по UDP

Реализован обмен сообщениями «Hello, server» и «Hello, client» по UDP.

**Код:** [сервер](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_1/server.py), [клиент](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_1/client.py).

![Сервер](images/task_1_server.webp)

![Клиент](images/task_1_client.webp)

## Задание 2. Вычисления через TCP

Вариант №2 — решение квадратного уравнения. Сервер вычисляет действительные корни по коэффициентам, полученным от клиента.

**Код:** [сервер](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_2/server.py), [клиент](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_2/client.py).

![Сервер](images/task_2_server.webp)

![Клиент](images/task_2_client.webp)

## Задание 3. Раздача HTML-страницы по HTTP

Сервер возвращает содержимое `index.html` в виде HTTP-ответа.

**Код:** [сервер](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_3/server.py), [HTML](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_3/index.html).

![HTTP-запросы](images/task_3_server.webp)

![Страница в браузере](images/task_3_browser.webp)

## Задание 4. Многопользовательский чат

Реализован TCP-чат с использованием `threading`, идентификацией пользователей и выходом по команде `/exit`.

**Код:** [сервер](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_4/server.py), [клиент](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_4/client.py).

![Сервер](images/task_4_server.webp)

![Клиент](images/task_4_client.webp)

## Задание 5. Веб-сервер GET/POST

POST добавляет оценку, GET возвращает журнал. Оценки группируются по дисциплинам и сохраняются в JSON.

**Код:** [сервер](https://github.com/hideomiamoto/ITMO_ICT_WebDevelopment_2026-2027/blob/main/students/k3340/laboratory_works/Sukhovarov_Maxim/laboratory_work_1/task_5/server.py).

![GET и POST запросы](images/task_5_server.webp)

![Журнал оценок](images/task_5_browser.webp)

## Вывод

Освоена работа с сокетами по протоколам UDP и TCP, многопоточность и обработка HTTP-запросов.
