# Практическое задание 1

Для взаимодействия с моделями Django была запущена интерактивная оболочка 

<img width="948" height="861" alt="image" src="https://github.com/user-attachments/assets/051bc939-5e38-42ef-952d-3dd2205a9ba7" />


Создание CarOwner
Для создания записей использовался метод `CarOwner.objects.create()`, который позволяет создать экземпляр модели и сразу сохранить его в базе данных.Для новых владельцев были указаны фамилия, имя и дата рождения.

<img width="756" height="257" alt="image" src="https://github.com/user-attachments/assets/7862d605-7e40-40c1-b6e3-5ec8e8958909" />


Создание  Automobile
Для каждого автомобиля были указаны регистрационный номер, марка, модель и цвет.

<img width="868" height="305" alt="image" src="https://github.com/user-attachments/assets/b08d068b-30e4-425c-803a-dad00f848007" />


Создание DriverLicense

<img width="865" height="385" alt="image" src="https://github.com/user-attachments/assets/f6dae3c4-f1f7-4e5c-92ff-6eb279e642b2" />


Создание связей между владельцами и автомобилями

<img width="696" height="308" alt="image" src="https://github.com/user-attachments/assets/be9dee37-bdcd-46b0-a087-b175e54f33cd" />


<img width="534" height="145" alt="image" src="https://github.com/user-attachments/assets/28c417f4-ed57-4a35-9053-b275c585c705" />


## Практическое задание 2
Все машины марки Toyota

<img width="784" height="144" alt="image" src="https://github.com/user-attachments/assets/61013455-9502-40eb-88a9-4d6a9c8c6810" />


Все владельцы с именем Иван

<img width="455" height="46" alt="image" src="https://github.com/user-attachments/assets/edeabbc8-f940-4adf-9b1d-1a2a64edb6b1" />


Получение водительского удостоверения по ID владельца

<img width="615" height="156" alt="image" src="https://github.com/user-attachments/assets/cfe51646-b211-43bb-ba79-f6dd39e043cf" />

 
 Поиск владельцев красных автомобилей
 
<img width="505" height="87" alt="image" src="https://github.com/user-attachments/assets/ec89bbed-fb6a-4e79-bd7e-6abf68d2309c" />


#### Поиск владельцев по году начала владения автомобилем

<img width="872" height="195" alt="image" src="https://github.com/user-attachments/assets/a9e55c5c-ad1b-449b-8e99-ae34ffe869c9" />


Вывод даты выдачи самого старшего водительского удостоверения

<img width="785" height="82" alt="image" src="https://github.com/user-attachments/assets/2e6ee1d6-d569-49d6-a021-16b27f78b658" />

Определение самой поздней даты владения автомобилем


<img width="785" height="82" alt="image" src="https://github.com/user-attachments/assets/f7506c2e-7b90-4273-b865-745ba6200013" />


Подсчёт количества автомобилей для каждого владельца

<img width="619" height="337" alt="image" src="https://github.com/user-attachments/assets/857fd777-03a6-4ca0-bde5-ed9744ceffcc" />


Подсчёт количества автомобилей каждой марки

<img width="851" height="126" alt="image" src="https://github.com/user-attachments/assets/318ec41a-8d1c-4e30-95dd-718b47ee0814" />


Сортировка владельцев по дате выдачи водительского удостоверения

<img width="851" height="68" alt="image" src="https://github.com/user-attachments/assets/fed41668-0a46-4c38-85b4-94b0104173bc" />


# Практическое задание. Эндпоинты для скилов

<img width="569" height="295" alt="image" src="https://github.com/user-attachments/assets/abb46492-decd-4ce7-96f1-186e0de7e613" />

<img width="585" height="283" alt="image" src="https://github.com/user-attachments/assets/7c537c93-76e2-41ae-8484-2fbe61a3049d" />


<img width="820" height="682" alt="image" src="https://github.com/user-attachments/assets/af4d3e1e-204e-400f-bb88-1ca24fb71960" />


<img width="812" height="751" alt="image" src="https://github.com/user-attachments/assets/343e7391-a4ea-42df-8dad-319b463c9f85" />

В ходе  работы был создан Django-проект с использованием Django REST Framework. Были разработаны модели Warrior, Profession, Skill и SkillOfWarrior, выполнены миграции базы данных, создан сериализатор для модели Skill и реализован API-эндпоинт для просмотра и добавления навыков.В процессе тестирования был выполнен GET-запрос, возвращающий список навыков, и POST-запрос для добавления нового навыка. POST-запрос завершился успешно со статусом HTTP 201 Created. 


<img width="814" height="803" alt="image" src="https://github.com/user-attachments/assets/418ae5ed-a20c-4b4a-8f1a-ad80a3ad049b" />

<img width="844" height="319" alt="image" src="https://github.com/user-attachments/assets/d16f5e15-0226-41b2-a9d3-80291ddad6e0" />


<img width="778" height="429" alt="image" src="https://github.com/user-attachments/assets/e6a24545-004f-4281-82d2-004a68d6f945" />

Созданы сериализаторы для моделей.Созданы API-представления для получения, создания, изменения и удаления данных. Настроены URL-адреса для API.
Проверен GET-запрос для получения списка навыков.Проверен POST-запрос для добавления навыка.Выполнен запрос для получения списка воинов с профессиями.Выполнен запрос для получения списка воинов с навыками.Получена информация об отдельном воине по ID. Изменены данные воина с помощью PATCH-запроса. Удалён воин с помощью DELETE-запроса.

Я выбрала вариант  №19 «Зоопарк»
Для выполнения работы в PyCharm создано виртуальное окружение `.venv310` на базе Python 3.10.11.Создан проект Django и zoo,  добавила  в список INSTALLED_APPS

Для хранения данных приложения установлен PostgreSQL . Для администрирования базы данных используется pgAdmin
В pgAdmin 4 выполнено подключение к  серверу PostgreSQL 18. Создана база данных zoo_lab

<img width="883" height="675" alt="image" src="https://github.com/user-attachments/assets/f2719f51-c695-4f68-be03-2a28130ee159" />


Django подключён к базе данных zoo_lab под ролью zoo_user

<img width="906" height="511" alt="image" src="https://github.com/user-attachments/assets/b901d57f-729c-4c87-a61b-9abac64f426c" />



В файле `zoo/models.py` описаны модели `Animal`, `Species`, `HabitatZone` и `Department`.Каждому животному присваивается уникальный первичный ключ `id`. Связи с видом, зоной обитания и отделом реализованы через `ForeignKey`. Миграция `zoo.0001_initial` создала четыре таблицы в PostgreSQL

<img width="928" height="279" alt="image" src="https://github.com/user-attachments/assets/8a69ae86-0449-446a-b22c-d2d133bca1b7" />



В `zoo/models.py` добавлены модели `Building`, `Enclosure` и `AnimalEnclosure`.Каждое здание закреплено за одним отделом и может содержать несколько вольеров

<img width="338" height="444" alt="image" src="https://github.com/user-attachments/assets/76efa2fe-c8ad-4a8a-9520-8fda7172b673" />


Сведения о птицах и рептилиях вынесены в таблицы `Bird` и `Reptile`

<img width="794" height="622" alt="image" src="https://github.com/user-attachments/assets/9897562a-809a-4ce6-bb15-dfaf2559513c" />

Для учёта сотрудников создана модель `Employee`, которая хранит уникальный табельный номер, ФИО, дату рождения и контактные данные. Связи «многие ко многим» между животными и сотрудниками реализованы через модели `AnimalKeeper` и `VeterinarianAssignment`.


<img width="714" height="631" alt="image" src="https://github.com/user-attachments/assets/9b673822-b577-4b78-97c4-66cd7431c72f" />



Для учёта приобретений создана модель `AnimalPurchase`, которая связывает животное с организацией-продавцом и хранит дату поступления. Модель `AnimalLease` хранит животное, зоопарк-владелец, зоопарк-арендатор, даты и стоимость договора.

Через `/api/species/` проверены создание записи, чтение, частичное обновление и удаление. После запроса `PATCH` повторный `GET` вернул обновлённое название вида.

<img width="875" height="414" alt="image" src="https://github.com/user-attachments/assets/c1be6a53-d1e5-4655-b3b8-f81dbeed0e47" />


При создании животного вид, зона обитания и отдел передаются по их идентификаторам. Запрос `GET /api/departments/<id>/animals/` возвращает данные отдела и вложенный список его животных. Связь «один ко многим» получена через `related_name="animals"


<img width="607" height="487" alt="image" src="https://github.com/user-attachments/assets/5dd765c2-db05-499b-b9ed-dfd62a0fd9a9" />

Запрос `GET /api/animals/1/keepers/` вернул данные животного и вложенный массив из двух сотрудников.
При создании размещения сериализатор проверяет принадлежность вольера отделу животного, корректность дат и пересечение периодов. Для обычного вольера дополнительно проверяется, свободен ли он на указанный период.

<img width="1093" height="763" alt="image" src="https://github.com/user-attachments/assets/5a064eb7-e5d7-42e8-9876-d7a3122d2067" />


Реализованы четыре аналитических GET-запроса: количество животных по отделам, животные в общих вольерах, другие животные в том же здании и список свободных вольеров.

<img width="1065" height="581" alt="image" src="https://github.com/user-attachments/assets/379b2ed4-5d65-45ec-a00a-ffada7af1163" />

Реализованы отчёты по действующей аренде и по истории исходящей аренды выбранного зоопарка. Для группировки использованы `values()` и `annotate()`.Отчёт по исходящей аренде содержит разбивку по категориям животных и зоопаркам-арендаторам, а также общий итог.

Через API созданы тип рациона и рацион с указанием состава.Типы рационов хранятся в справочнике `DietType`. Модель `Diet` содержит название и состав рациона и ссылается на его тип. Модель `AnimalDiet` связывает животное с рационом и хранит даты начала и окончания назначения. Это позволяет сохранять историю смены рационов.
Создаю тип рациона

<img width="1055" height="289" alt="image" src="https://github.com/user-attachments/assets/73ca88c8-a020-4d9e-b427-b4858781bb15" />

Создаю рацион этого типа

<img width="776" height="140" alt="image" src="https://github.com/user-attachments/assets/78557473-ac9f-4628-9827-982442ce9a7f" />

Назначаю рацион животному

<img width="1054" height="203" alt="image" src="https://github.com/user-attachments/assets/5f7a6b37-7d0a-42ec-b2b0-8bf121bbf245" />


создаю животное 

<img width="916" height="240" alt="image" src="https://github.com/user-attachments/assets/65a71aa4-dfb3-4b16-a3ff-3743cc70bf3e" />

размещаю во втором вольере 

<img width="1043" height="236" alt="image" src="https://github.com/user-attachments/assets/a77063c3-cef0-4786-9fb2-e705ffd44c6d" />

Животные `Amur` и `Taiga` размещены в разных вольерах одного здания.

<img width="1062" height="298" alt="image" src="https://github.com/user-attachments/assets/bf59947c-e763-4eb0-a9f1-99bc25747657" />

Вывод. Разработан REST API для учёта животных зоопарка. На тестовых данных проверены сохранение записей в PostgreSQL.
