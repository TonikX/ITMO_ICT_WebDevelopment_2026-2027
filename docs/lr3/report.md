# Отчёт лабораторной работы №3

### Цель работы
Oвладеть практическими навыками по реализации REST API средствами Django REST Framework.

Программное обеспечение: Python 3.6+, Django 3, Django REST Framework (DRF), PostgreSQL.

## 1. Предметная область
**Вариант 19 — «Зоопарк».**

Разрабатываемая информационная система предназначена для учёта животных и организации их содержания в зоопарке.

Система позволяет хранить сведения о животных и их видах, зонах естественного обитания, рационах питания, размещении в вольерах, сотрудниках, смотрителях и ветеринарах. Также предусмотрен учёт приобретения и аренды животных, дополнительных характеристик вольеров, зимовки птиц и зимней спячки животных.

В системе учитывается история размещения животных и их взаимодействия с сотрудниками. На основе накопленных данных формируются аналитические запросы, позволяющие получать информацию о количестве животных по отделам, занятости вольеров и операциях аренды.

## 2. Проектирование базы данных

База данных разработана в соответствии с согласованной с преподавателем схемой предметной области.

Полное описание сущностей, их атрибутов, ограничений и назначение таблиц приведено в отдельном документе: 
https://docs.google.com/document/d/105tCGtz0UkeXMn3ycM4yFffzvCPKnFVqXAGDFLFiGHs/edit?usp=sharing

Ниже представлена итоговая IDEF1X-модель базы данных, отражающая основные сущности и связи между ними.

![Базы данных](images/db_idef1x.png)

## 3. Реализация серверной части

### 3.1 Структура Django-проекта

Серверная часть приложения реализована на основе фреймворка Django и Django REST Framework. Проект разделён на конфигурационную часть config и приложение zoo, реализующее предметную область зоопарка.

Проект состоит из конфигурационной части config и основного приложения zoo:
```
laboratory_work_3/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── zoo/
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── .env
├── .gitignore
└── manage.py
```

### 3.2 Модели Django

Модели предметной области реализованы в файле zoo/models.py. Каждая модель Django соответствует сущности спроектированной базы данных.

Основные группы моделей:
- AnimalSpecies — справочник видов животных;
- Animal — информация о животных;
- HabitatZone — зоны естественного обитания;
- DietType, Diet, AnimalDiet — типы и рационы питания, а также история назначения рационов;
- Department, Building, Enclosure — отделы, здания и вольеры;
- Feature, EnclosureFeature — дополнительные характеристики вольеров;
- AnimalPlacement — история размещения животных в вольерах;
- Employee, Keeper, Veterinarian — сотрудники, смотрители и ветеринары;
- AnimalKeeper, AnimalVeterinarian — связи животных с сотрудниками;
- Organization, AnimalRental, AnimalPurchase — организации, аренда и приобретение животных;
- BirdWintering, AnimalHibernation — специальные сведения о зимовке птиц и спячке животных.

Для связи моделей используются стандартные отношения Django ORM: ForeignKey, OneToOneField и ManyToManyField с промежуточными моделями.

Например, каждое животное относится к определённому виду:

```
class Animal(models.Model):
    species = models.ForeignKey(
        AnimalSpecies,
        on_delete=models.PROTECT,
        related_name='animals'
    )
```

Тогда один экземпляр AnimalSpecies может быть связан с несколькими объектами Animal, а через related_name='animals' можно получить животных определённого вида:

```
species.animals.all()
```

Для размещения животных используется отдельная модель AnimalPlacement. Она позволяет хранить не только текущий вольер, но и историю перемещений животного:

```
class AnimalPlacement(models.Model):
    animal = models.ForeignKey(
        Animal,
        on_delete=models.PROTECT,
        related_name='placements'
    )
    enclosure = models.ForeignKey(
        Enclosure,
        on_delete=models.PROTECT,
        related_name='animal_placements'
    )
    start_placement = models.DateField()
    end_placement = models.DateField(null=True, blank=True)
```
Наличие end_placement = NULL используется для определения текущего размещения животного.

Связи «многие-ко-многим» также реализованы через отдельные промежуточные модели. Например, одно животное может обслуживаться несколькими смотрителями, а один смотритель может обслуживать нескольких животных. Для этого используется модель AnimalKeeper.

Аналогичный принцип применяется для связи животных с ветеринарами через AnimalVeterinarian.

Для ограничения удаления связанных объектов в критически важных отношениях используется on_delete=models.PROTECT. Это предотвращает удаление записи, если на неё существуют ссылки из других таблиц.

В моделях также определены ограничения целостности данных. Например, для временных связей проверяется, что дата окончания не может быть раньше даты начала. Дополнительные ограничения позволяют поддерживать согласованность данных непосредственно на уровне базы данных.

### 3.3 Миграции и PostgreSQL

В качестве СУБД проекта используется PostgreSQL. Подключение к базе данных настроено в файле config/settings.py через стандартный механизм Django DATABASES.

Конфигурация использует переменные окружения для параметров подключения:
```
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', '127.0.0.1'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}
```

После реализации моделей была создана миграция приложения zoo:

```
python manage.py makemigrations zoo
```

![makemigrations](images/makemigration_zoo.png)

В результате была создана начальная миграция 0001_initial.py, содержащая создание основных сущностей базы данных, включая AnimalSpecies, Animal, Department, Building, Enclosure, AnimalPlacement, AnimalPurchase, AnimalRental, AnimalDiet и связанные таблицы.

Для применения миграций использовалась команда:

```
python manage.py migrate
```
![migrate](images/migrate_zoo.png)

Тогда применены миграции стандартных приложений Django и приложения zoo, включая миграцию zoo.0001_initial.

## 4. Реализация REST API

### 4.1 Сериализаторы - Serializers

Для преобразования объектов Django ORM в JSON и обратно в приложении используются сериализаторы Django REST Framework. Они реализованы в файле zoo/serializers.py.

Сериализаторы выполняют несколько основных задач:
- преобразуют объекты моделей в JSON при выполнении GET-запросов;

- преобразуют входные JSON-данные в объекты Django при POST, PUT и PATCH;

- выполняют проверку корректности передаваемых данных;

- позволяют формировать вложенные ответы для связанных сущностей.

Для большинства моделей используется стандартный ModelSerializer. Например, сериализатор вида животного содержит основные поля модели:

```
class AnimalSpeciesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalSpecies
        fields = '__all__'
```

Для реализации требования о получении связанных объектов были использованы вложенные сериализаторы. Например, при запросе информации о виде животного дополнительно возвращается список животных этого вида:

```
class AnimalSpeciesDetailSerializer(serializers.ModelSerializer):
    animals = AnimalShortSerializer(many=True, read_only=True)

    class Meta:
        model = AnimalSpecies
        fields = '__all__'
```

Поле animals использует related_name='animals', заданный в модели Animal. Параметр many=True указывает, что одному виду может соответствовать несколько животных.

Аналогичный подход используется для реализации вложенного ответа для связи многие-ко-многим. Например, при запросе информации о рационе можно получить связанные назначения рациона животным:

```
class DietDetailSerializer(serializers.ModelSerializer):
    animal_diets = AnimalDietNestedSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Diet
        fields = '__all__'
```

Кроме преобразования данных, сериализаторы используются для реализации валидации бизнес-правил. Например, для модели BirdWintering проверяется, что запись относится именно к птице:

```
def validate_animal(self, animal):
    if animal.species.animal_class != AnimalSpecies.AnimalClass.BIRD:
        raise serializers.ValidationError(
            'Only birds can have wintering records.'
        )
    return animal
```

Для периода спячки дополнительно проверяется корректность дат:

```
def validate(self, attrs):
    start = attrs.get('start_hibernation')
    end = attrs.get('end_hibernation')

    if start and end and end < start:
        raise serializers.ValidationError(
            'end_hibernation must be greater than or equal to start_hibernation.'
        )

    return attrs

```
### 4.2 Представления - ViewSet
Представления REST API реализованы в файле zoo/views.py с использованием Django REST Framework. Для основных сущностей приложения применён класс ModelViewSet, который предоставляет стандартные операции CRUD:

- GET — получение списка объектов или отдельного объекта;

- POST — создание нового объекта;

- PUT — полное обновление объекта;

- PATCH — частичное обновление объекта;

- DELETE — удаление объекта.

Пример реализации представления для видов животных:

```
class AnimalSpeciesViewSet(viewsets.ModelViewSet):
    queryset = AnimalSpecies.objects.all()
    serializer_class = AnimalSpeciesSerializer

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AnimalSpeciesDetailSerializer
        return AnimalSpeciesSerializer
```

В данном случае для обычного списка видов используется AnimalSpeciesSerializer, а при получении конкретного вида (retrieve) используется AnimalSpeciesDetailSerializer. Это позволяет при запросе отдельного объекта дополнительно возвращать связанные данные о животных.

Аналогичный механизм используется для модели Diet:

```
class DietViewSet(viewsets.ModelViewSet):
    queryset = Diet.objects.all()
    serializer_class = DietSerializer

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DietDetailSerializer
        return DietSerializer
```

Для остальных сущностей используются стандартные ModelViewSet с соответствующими queryset и сериализатором.

### 4.3 Маршрутизация URL

Маршрутизация URL реализована в файле zoo/urls.py с использованием DefaultRouter из Django REST Framework.
```
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

router.register(
    r'species',
    AnimalSpeciesViewSet,
    basename='species'
)

router.register(
    r'animals',
    AnimalViewSet,
    basename='animals'
)

router.register(
    r'diets',
    DietViewSet,
    basename='diets'
)

urlpatterns = router.urls

```

DefaultRouter автоматически формирует URL-маршруты для зарегистрированных ViewSet. Поэтому для каждой сущности не требуется отдельно создавать маршруты для GET, POST, PUT, PATCH и DELETE.

В проекте зарегистрированы маршруты для основных сущностей предметной области, в том числе:

- species — виды животных;

- animals — животные;

- habitat-zones — зоны обитания;

- diet-types — типы питания;

- diets — рационы;

- departments — отделы;

- buildings — здания;

- enclosures — вольеры;

- features — характеристики вольеров;

- animal-placements — размещение животных;

- employees — сотрудники;

- keepers — смотрители;

- veterinarians — ветеринары;

- bird-wintering — сведения о зимовке птиц;

- animal-hibernation — сведения о спячке животных.

Например, для animals автоматически доступны следующие операции:

GET     /api/animals/
POST    /api/animals/
GET     /api/animals/{id}/
PUT     /api/animals/{id}/
PATCH   /api/animals/{id}/
DELETE  /api/animals/{id}/

### 4.4 Проверка бизнес-правил и валидация данных
Помимо стандартной проверки типов и обязательных полей, в серверной части реализована валидация бизнес-правил предметной области. Основная часть таких проверок выполняется на уровне сериализаторов Django REST Framework.

Для записей о зимовке птиц проверяется соответствие животного классу BIRD. Это предотвращает создание записи о зимовке для животного другого класса.

Для периода спячки реализована проверка последовательности дат:

```
def validate(self, attrs):
    start = attrs.get('start_hibernation')
    end = attrs.get('end_hibernation')

    if start and end and end < start:
        raise serializers.ValidationError(
            'end_hibernation must be greater than or equal to start_hibernation.'
        )

    return attrs
```

Аналогичные проверки периода действия реализованы для связанных сущностей:

- AnimalDiet — период действия рациона;

- AnimalPlacement — период размещения животного;

- AnimalKeeper — период работы смотрителя с животным;

- AnimalVeterinarian — период обслуживания животного ветеринаром;

- AnimalRental — период аренды животного.

Также проверяется корректность ссылок на связанные объекты. Например, при создании объекта с внешним ключом нельзя указать несуществующий идентификатор связанной сущности.

Для сохранения ссылочной целостности в моделях используются ограничения PROTECT. Поэтому удаление объекта, на который ссылаются другие записи, не допускается при наличии зависимых данных.

### 4.5 Вложенные запросы и связи между сущностями

Для отображения связанных объектов в REST API были реализованы вложенные сериализаторы. Это позволяет получать информацию о сущности вместе с объектами, связанными с ней отношениями 1:N и M:N.

Для связи один-ко-многим в модели Animal с моделью AnimalSpecies используется параметр related_name='animals'. Благодаря этому при запросе конкретного вида можно получить список всех животных данного вида.

Пример запроса:

```
GET /api/species/{id}/
```

В ответе помимо информации о виде возвращается вложенный список связанных животных.

Для связи многие-ко-многим используется промежуточная модель. Например, модель AnimalDiet связывает животных и рационы. При запросе конкретного рациона можно получить связанные назначения этого рациона животным:

GET /api/diets/{id}/

### 4.6 CRUD-операции и тестирование REST API

После реализации моделей, сериализаторов, представлений и маршрутизации была выполнена проверка работы REST API.

Для основных сущностей были протестированы стандартные CRUD-операции:

GET — получение списка объектов и отдельного объекта;

POST — создание новой записи;

PUT — полное обновление существующей записи;

PATCH — частичное обновление записи;

DELETE — удаление записи.

Например, для работы с животными используются следующие запросы:

GET     /api/animals/
GET     /api/animals/{id}/
POST    /api/animals/
PUT     /api/animals/{id}/
PATCH   /api/animals/{id}/
DELETE  /api/animals/{id}/

При тестировании проверялись как успешные запросы с корректными данными, так и запросы с некорректными значениями. В последнем случае API возвращает сообщение об ошибке и не сохраняет некорректные данные.

Также были проверены вложенные GET-запросы для связей 1:N и M:N, рассмотренные в предыдущем разделе.

## 5. Аналитические запросы
### 5.1. Количество животных по отделам
Первый запрос определяет общее количество животных для каждого отдела зоопарка.

```
from django.db.models import Count

departments = Department.objects.annotate(
    animal_count=Count(
        'buildings__enclosures__animal_placements',
        filter=Q(
            buildings__enclosures__animal_placements__end_placement__isnull=True
        ),
        distinct=True
    )
)

for department in departments:
    print(
        department.name_department,
        department.animal_count
    )

```

В запросе учитываются только актуальные размещения животных, у которых end_placement не указан. Параметр distinct=True позволяет избежать повторного подсчёта одного животного при наличии нескольких связанных записей.

В запросе учитываются только актуальные размещения животных, у которых end_placement не указан. Параметр distinct=True позволяет избежать повторного подсчёта одного животного при наличии нескольких связанных записей.

Результат запроса:

![query1](images/query1.png)

### 5.2. Животные в коммунальных вольерах
Второй запрос выводит всех животных, которые в данный момент находятся в вольерах типа COMMUNAL.

```
communal_animals = Animal.objects.filter(
    placements__enclosure__type_enclosure='COMMUNAL',
    placements__end_placement__isnull=True
).distinct()

for animal in communal_animals:
    placement = animal.placements.filter(
        enclosure__type_enclosure='COMMUNAL',
        end_placement__isnull=True
    ).first()

    print(
        animal.id_animal,
        animal.name_animal,
        placement.enclosure.num_enclosure
    )

```

Связь с вольером выполняется через AnimalPlacement. Дополнительная проверка end_placement__isnull=True позволяет учитывать только текущее размещение животного.

Результат запроса:

![query2](images/query2.png)

### 5.3. Животные в одном здании

Третий запрос позволяет для заданного животного определить других животных, находящихся в том же здании.

Сначала определяется текущее размещение заданного животного, после чего через связанный вольер определяется здание:
Третий запрос позволяет для заданного животного определить других животных, находящихся в том же здании.

Сначала определяется текущее размещение заданного животного, после чего через связанный вольер определяется здание:

```
animal = Animal.objects.get(id_animal=1)

placement = animal.placements.filter(
    end_placement__isnull=True
).select_related(
    'enclosure__building'
).first()

building = placement.enclosure.building
```

После определения здания выбираются все другие животные, имеющие актуальное размещение в любом вольере этого здания:

```
animals_in_building = Animal.objects.filter(
    placements__enclosure__building=building,
    placements__end_placement__isnull=True
).exclude(
    id_animal=animal.id_animal
).distinct()

for other_animal in animals_in_building:
    print(
        other_animal.id_animal,
        other_animal.name_animal
    )
```

Запрос учитывает все вольеры здания, а не только тот вольер, в котором находится выбранное животное.

Результат запроса:

![query3](images/query3.png)

### 5.4. Пустые вольеры

Четвёртый запрос определяет вольеры, в которых в настоящее время нет животных.

Сначала выбираются вольеры, имеющие актуальные размещения:

```
occupied_enclosures = Enclosure.objects.filter(
    animal_placements__end_placement__isnull=True
)
```

Затем из общего списка исключаются занятые вольеры:

```
empty_enclosures = Enclosure.objects.exclude(
    id_enclosure__in=occupied_enclosures
)

list(empty_enclosures.values(
    'id_enclosure',
    'num_enclosure',
    'type_enclosure',
    'building__name_building'
))
```

В результате были найдены пустые вольеры:

A-01 — коммунальный;

H-02 — индивидуальный.

Результат запроса:
![query4](images/query4.png)

### 5.5. Животные, предоставленные в аренду

Пятый запрос анализирует данные об аренде животных и для каждой организации определяет количество предоставленных животных и общую стоимость аренды.

Для группировки данных по организации используется values() совместно с annotate():
```
from django.db.models import Count, Sum

rental_statistics = AnimalRental.objects.values(
    'organization__name_organization'
).annotate(
    animal_count=Count('animal', distinct=True),
    total_cost=Sum('cost_rental')
).order_by(
    'organization__name_organization'
)
```

Результат содержит для каждой организации:
- название организации;
- количество предоставленных в аренду животных;
- общую стоимость аренды.

Результат запроса:

![query5](images/query5.png)

### 5.6. Итоговый отчёт по аренде

Последний запрос формирует расширенный аналитический отчёт по предоставленным животным. Данные группируются по классу животных и организации, после чего рассчитываются количество животных и стоимость аренды.

Группировка по классу животного выполняется через связанную модель AnimalSpecies:

```
rental_report = AnimalRental.objects.values(
    'animal__species__animal_class',
    'organization__name_organization'
).annotate(
    animal_count=Count('animal', distinct=True),
    total_cost=Sum('cost_rental')
).order_by(
    'animal__species__animal_class',
    'organization__name_organization'
)
```

На основании полученных данных формируется итоговая информация:

- количество арендованных животных по классу;

- стоимость аренды по классу;

- количество животных по организации;

- стоимость аренды по организации;

- общая стоимость всех аренд.

Для получения общей суммы используется агрегат Sum:

```
overall_total = AnimalRental.objects.aggregate(
    total=Sum('cost_rental')
)['total']
```

Таким образом, данный запрос позволяет получить сводный отчёт как в разрезе отдельных классов и организаций, так и по всей системе аренды.

Результат запроса:

![query6](images/query6_1.png)

![query6](images/query6_2.png)

![query6](images/query6_3.png)

## 6. Тестирование API
В процессе тестирования были проверены следующие HTTP-методы:

- GET — получение списка объектов и отдельного объекта;
- POST — создание нового объекта;
- PUT — полное обновление существующего объекта;
- PATCH — частичное обновление объекта;
- DELETE — удаление объекта.

**Получение данных**

Сначала была проверена операция GET. Запрос к endpoint сущности позволяет получить список существующих объектов. При обращении к URL конкретного объекта возвращается информация только о выбранной записи.

![GET](images/get_1.png)

![GET](images/get_2.png)

![GET](images/get_3.png)

**Создание объекта**

Для проверки создания новой записи использовался метод POST.

![POST](images/post_1.png)

![POST](images/post_2.png)

![POST](images/post_3.png)

После выполнения запроса сервер возвращал созданный объект с присвоенным идентификатором, что подтверждает успешное сохранение данных в базе данных.

**Полное обновление объекта**

Для проверки полного обновления использовался метод PUT. В запросе передавались все необходимые поля существующего объекта.

![PUT](images/put.png)

После выполнения запроса данные объекта были полностью заменены переданными значениями.

**Частичное обновление объекта**

Метод PATCH использовался для проверки частичного изменения данных. В отличие от PUT, при выполнении PATCH передавалось только изменяемое поле или набор полей.

![PATCH](images/patch.png)

После выполнения запроса остальные данные объекта сохранялись без изменений.

**Удаление объекта**

Для проверки удаления использовался метод DELETE. 

![DELETE](images/delete.png)

После успешного выполнения запроса объект удалялся из базы данных и переставал возвращаться при последующих GET-запросах.

## 7. Вывод

В ходе выполнения лабораторной работы была реализована серверная часть приложения для управления данными зоопарка с использованием **Django**, **Django REST Framework** и **PostgreSQL**.

В рамках работы была реализована реляционная модель предметной области, включающая информацию о животных, видах, отделах, зданиях, вольерах, рационе питания, сотрудниках, организациях и аренде животных. Между сущностями были реализованы необходимые связи и ограничения целостности данных.

## Запуск программы

Для запуска серверной части приложения необходимо установить зависимости проекта и настроить подключение к PostgreSQL. Параметры подключения к базе данных хранятся в переменных окружения и не указываются непосредственно в исходном коде.

Перед первым запуском необходимо применить миграции:

```
python manage.py makemigrations
python manage.py migrate
```

После успешного применения миграций сервер Django запускается командой:

```
python manage.py runserver
```

По умолчанию приложение доступно по адресу: 

```
http://127.0.0.1:8000/
```

REST API доступен через соответствующие маршруты, например:

```
http://127.0.0.1:8000/api/animals/
```
