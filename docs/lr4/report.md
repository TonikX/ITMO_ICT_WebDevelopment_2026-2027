# Отчет лабораторная 4

### Практическая работа 4.2
Были установлены Node.js, пакетный менеджер npm и Vue CLI. С помощью команды npm init vue@latest был создан проект Vue.js. Дополнительно установлены библиотеки Vue Router и Axios. После установки зависимостей выполнен запуск приложения командой npm run dev.

### Практическая работа 4.2
Были установлены Node.js, пакетный менеджер npm и Vue CLI. С помощью команды npm init vue@latest был создан проект Vue.js. Дополнительно установлены библиотеки Vue Router и Axios. После установки зависимостей выполнен запуск приложения командой npm run dev.
<img width="857" height="289" alt="image" src="https://github.com/user-attachments/assets/ff3604d9-9bcd-4d47-8928-f12f4d642b64" />


Было создано представление `Warriors.vue` для получения данных с серверной части приложения. Для выполнения GET-запросов использована библиотека Axios.
<img width="666" height="141" alt="image" src="https://github.com/user-attachments/assets/a1a01956-6b2c-47ff-82e3-e79a1178ca8f" />

<img width="745" height="245" alt="image" src="https://github.com/user-attachments/assets/278bc85d-049c-4e66-a506-e81e749ffa41" />


В ходе практической работы были изучены основные принципы Vue.js, создание компонентов, маршрутизация, передача данных между компонентами и выполнение HTTP-запросов с помощью Axios.
### Практическая работа 4.3
Для настройки CORS была установлена библиотека django-cors-headers
В файле `settings.py` в список `INSTALLED_APPS` было добавлено приложение:
corsheaders

Для проверки настроек был выполнен OPTIONS-запрос
<img width="876" height="353" alt="image" src="https://github.com/user-attachments/assets/6c15725a-7b07-4ec5-ac5c-374799acf27c" />


## Лабораторная часть
установила виртуальное окружение 
<img width="832" height="169" alt="image" src="https://github.com/user-attachments/assets/dfec61c6-06cd-427d-97e6-cf1b8ff71307" />

Для обеспечения независимости лабораторных работ была создана отдельная база данных  zoo_lab4.Выполнена настройка подключения к базе данных и применены миграции Django. Пароль подключения хранится в переменной окружения.
<img width="342" height="150" alt="image" src="https://github.com/user-attachments/assets/945fe000-bebf-40af-969d-151a2127adec" />


<img width="913" height="366" alt="image" src="https://github.com/user-attachments/assets/811e044a-82be-4439-88ea-c530387819c1" />


Реализация интерфейсов авторизации
<img width="282" height="277" alt="image" src="https://github.com/user-attachments/assets/61ff2c81-737c-4bd9-991e-9f37a322ad27" />

создаю папки 
Для оформления пользовательских интерфейсов была подключена библиотека Vuetify. Для взаимодействия с серверной частью настроена библиотека Axios.

Страница с оформлением Vuetify
<img width="874" height="381" alt="image" src="https://github.com/user-attachments/assets/c56c3152-6701-4e0d-bcd6-bcc56830a5b3" />


Реализация регистрации пользователя
Создаю файл RegisterView
Регистрация пользователя осуществляется посредством POST-запроса к API /auth/users/ с использованием библиотеки Axios.еализована проверка совпадения паролей и обработка ошибок серверной части
<img width="941" height="763" alt="image" src="https://github.com/user-attachments/assets/e9b46a40-9433-433c-9adc-a79c14f8fa90" />

<img width="430" height="138" alt="image" src="https://github.com/user-attachments/assets/015ac7b0-ba54-4700-9cc3-665c2c700f66" />

<img width="534" height="732" alt="image" src="https://github.com/user-attachments/assets/113d30b0-264d-4de9-861b-5622b1744195" />


Разработан компонент LoginView.vue, содержащий форму входа пользователя в систему.Полученный токен сохраняется в локальном хранилище браузера и используется при последующих запросах к серверу.
<img width="591" height="657" alt="image" src="https://github.com/user-attachments/assets/7458a8e4-5891-44b7-82d3-efc2871a4478" />

<img width="859" height="415" alt="image" src="https://github.com/user-attachments/assets/603283fc-dac6-4592-8595-901bbdd2ee9f" />


Добавлена кнопка личный кабинет и ProfileView.vue
<img width="829" height="767" alt="image" src="https://github.com/user-attachments/assets/68102c72-dc77-47c8-9de0-aeffbc036fb1" />

Реализована проверка совпадения новых паролей, обработка ошибок и отображение уведомлений. Доступ к личному кабинету осуществляется через защищённый маршрут.


Разработана главная страница информационной системы зоопарка, содержащая навигационные карточки основных функциональных разделов.
<img width="829" height="757" alt="image" src="https://github.com/user-attachments/assets/6333ed8a-8b8a-499a-9423-31b0a83a5357" />


Реализация интерфейса учёта животных
Разработан  AnimalsView.vue, реализованы поиск по имени и фильтрация по виду животного и отделу.
<img width="761" height="659" alt="image" src="https://github.com/user-attachments/assets/c4f2c6c7-97c6-4ad1-829f-c59cbed56f3e" />


Добавлена более подробная информация о животных 
В карточке отображаются основные характеристики животного, дополнительные сведения о птицах и рептилиях, история назначения рационов и размещения в вольерах, информация о закреплённых смотрителях и ветеринарах.
<img width="760" height="753" alt="image" src="https://github.com/user-attachments/assets/72e9ef03-8a17-4443-9de0-ee705d355004" />

<img width="724" height="497" alt="image" src="https://github.com/user-attachments/assets/361af936-daab-4413-90be-1c87d15fe2f6" />


Разработан DietsView.vue, содержащий три вкладки: управление рационами, управление типами рационов и история кормления животных.Реализованы добавление, редактирование и удаление рационов, назначение рационов животным с указанием периода действия
<img width="720" height="476" alt="image" src="https://github.com/user-attachments/assets/21d6d063-423a-4083-90b4-c12624a9f793" />

<img width="752" height="461" alt="image" src="https://github.com/user-attachments/assets/ff677793-2496-4d8f-a9de-9e218d2a0982" />

<img width="764" height="631" alt="image" src="https://github.com/user-attachments/assets/5ef629a8-b4d8-4a7f-9612-c31dce26cdd1" />



 Реализация интерфейса управления размещением животных
 Интерфейс содержит пять вкладок: отделы, здания, вольеры, зоны обитания и размещение животных. Реализованы просмотр, добавление, редактирование и удаление записей.
Реализована возможность переселения животных между вольерами одного отдела с сохранением истории перемещений. При назначении вольера осуществляется фильтрация доступных вариантов по отделу животного.

<img width="769" height="650" alt="image" src="https://github.com/user-attachments/assets/684718c4-01fd-4aa6-a0cd-c376d6e87fd4" />


Реализация интерфейса управления сотрудниками
Для каждого сотрудника предусмотрена карточка, содержащая персональные и контактные данные, список животных под присмотром и сведения о ветеринарном обслуживании. Реализовано назначение нескольких смотрителей и ветеринаров одному животному. Предусмотрена проверка повторного назначения сотрудника
<img width="734" height="752" alt="image" src="https://github.com/user-attachments/assets/05bfe381-6cb0-4af6-84b9-eec1633ea725" />


Реализация интерфейса учёта аренды и приобретения животных
Разработан  LeasesView.vue, предназначенный для учёта приобретения и аренды животных.При оформлении аренды указываются животное, зоопарк-владелец, зоопарк-арендатор, период и стоимость аренды. Предусмотрено отображение текущего статуса аренды.
Реализована проверка корректности сроков и стоимости аренды, а также проверка различия владельца и арендатора.
<img width="825" height="723" alt="image" src="https://github.com/user-attachments/assets/8bbe1da1-55d8-467b-bfb0-d4f872de068b" />



 Реализация интерфейса статистики и отчётности
Реализованы интерфейсы выполнения шести аналитических запросов:
1. Определение количества животных по отделам зоопарка.
2. Получение списка животных, размещённых в общих вольерах.
3. Получение списка животных, находящихся в одном здании с выбранным животным.
4. Получение списка свободных вольеров.
5. Определение количества и стоимости арендованных животных по зоопаркам-владельам.
6. Формирование сводного отчёта по исходящей аренде животных.
<img width="739" height="799" alt="image" src="https://github.com/user-attachments/assets/2b5e60b2-d930-4c2d-8523-9bd29dcf6fc7" />

<img width="699" height="843" alt="image" src="https://github.com/user-attachments/assets/e0059fa6-1728-42bf-a9f8-04f6cfa7fbde" />
