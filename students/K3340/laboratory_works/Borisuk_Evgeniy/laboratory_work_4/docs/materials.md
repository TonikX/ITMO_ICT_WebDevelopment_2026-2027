# Условие и материалы

Проверено 5 декабря 2026 года. Источники требований:

- [README актуального репозитория, раздел ЛР4](https://github.com/TonikX/ITMO_ICT_WebDevelopment_2026-2027#лабораторная-работа-4-реализация-клиентской-части-средствами-vuejs).
- [Задание в документации курса](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/assignment/).
- [Исходник задания документации](https://github.com/rendex85/ITMO_ICT_WebDevelopment_Docs/blob/main/docs/lab4/assignment.md).
- [Теория Vue.js](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/theory/).
- [Практика 4.1: JavaScript](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/practice1/).
- [Практика 4.2: Vue.js](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/practice2/).
- [Практика 4.3: CORS](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab4/practice3/).

Сайт документации не открылся инструментом веб-чтения, поэтому содержание
проверено по исходникам `docs/lab4/` его GitHub-репозитория.

## Что требуется

1. Продолжить вариант ЛР3 на Vue.js.
2. Выполнить практику 4.2 и настроить CORS сервера по практике 4.3.
   Практику 4.1 можно пропустить при базовом знании JS; сдавать её не нужно.
3. До реализации согласовать с преподавателем список предметных интерфейсов.
4. Обязательно реализовать регистрацию, вход и изменение учётных данных.
5. Реализовать согласованные интерфейсы с настоящим API ЛР3.
6. Подключить Vuetify или аналогичную библиотеку компонентов.
7. Описать интерфейсы средствами MkDocs и включить страницы в общий отчёт.
8. Подготовить код в принятой структуре форка и защитить работу лично
   либо предоставить видео согласно условиям потока.


## Практические работы

В практике 4.2 маршрут /hi показывает компонент, а /warriors объединяет форму и список. После успешного POST дочерняя форма отправляет событие created. Родитель повторно выполняет GET и читает results. Проект расположен в practical_works/Borisuk_Evgeniy/warriors_vue.

В практике 4.3 сервер из этой ветки использует django-cors-headers. CorsMiddleware стоит до CommonMiddleware. Разрешены только http://localhost:5173 и http://127.0.0.1:5173. Для прямого междоменного запроса с Authorization браузер сначала проверяет разрешения через OPTIONS. Через Vite proxy браузер обращается к собственному origin. Отдельные тесты api/test_cors.py проверяют разрешённый и посторонний origin.
