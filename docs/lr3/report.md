# ЛР3. Реализация серверной части приложения средствами Django и Django REST Framework

**Вариант:** 13 — Товарно-сырьевая биржа

**Цель работы:** овладеть практическими навыками реализации REST API средствами Django REST Framework.

Для работы использовались Python 3.11, Django 5.2.18, Django REST Framework, Djoser и PostgreSQL. В существующем Django-проекте были созданы приложения `warriors_app` и `exchange_app`.

---

## Модель данных

Для хранения информации о торгах используется PostgreSQL. Товары разных производителей могут входить в одну партию. Биржа приобретает партии, рассчитывает стоимость товаров и комиссию брокера.

### Основные сущности:

- **User** — пользователь (используется модель из ЛР2, добавлено поле role).
- **BrokerageOffice**, **Broker** — брокерские конторы и брокеры с фиксированным ежемесячным взносом.
- **TradingSession** — торговая сессия (номер, дата, статус).
- **ProductType**, **MeasurementUnit** — виды товаров и единицы измерения.
- **Manufacturer**, **Product** — производитель и товар (уникальный код, название, дата производства, срок хранения).
- **Lot**, **LotItem** — партия и её состав (товар, количество, цена за единицу, условие предоплаты в партии).
- **Deal** — договор покупки партии, сумма и даты заключения и отгрузки.
- **BrokerPayment**, **ManufacturerPayment** — выплаты брокерам и производителям.
- **OfficeContribution** — ежемесячные взносы брокеров.

**ER-диаграмма**

![Диаграмма](img/diagram.png)

На диаграмме представлена схема предметной области. В Django используется существующая модель пользователя `project_first_app.User`. Связь между партией и договором, а также между договором и выплатой брокеру реализована как один к одному. Даты отгрузки и оплаты могут быть пустыми до соответствующей операции.

## Практические работы

**Практика 3.1 — Django ORM**

В приложении `project_first_app` созданы автовладельцы, автомобили, удостоверения и записи о владении. Выполнены запросы на фильтрацию и агрегацию. Запросы сохранены в файлах `practice_3_1_create.py`, `practice_3_1_filter.py` и `practice_3_1_aggregate.py`. Например, для получения машин определённой марки используется `Car.objects.filter(brand='Toyota')`, для подсчёта количества машин каждой марки — `Car.objects.values('brand').annotate(count=Count('id'))`.

**Практика 3.2 — Django REST Framework**

В приложении `warriors_app` созданы модели Warrior, Profession, Skill и промежуточная модель SkillOfWarrior. Реализованы эндпоинты для просмотра, добавления, изменения и удаления объектов, а также вложенные сериализаторы профессий и навыков.

![Список воинов](img/warriors.png)

![Информация о воине](img/warrior_detail.png)

## Ключевые блоки кода

**Связи между моделями (models.py)**

В модели Lot используется связь многие ко многим с товарами через промежуточную модель LotItem. В ней хранятся количество товара и цена за единицу. Ниже приведён фрагмент модели Lot.

```python
products = models.ManyToManyField(Product, through='LotItem', related_name='lots')
```

---

**CRUD и вложенные объекты (serializers.py, views.py)**

Для основных сущностей используются ModelSerializer и ModelViewSet. Маршруты создаются через DefaultRouter. Доступ к управлению биржей разрешён пользователям с правами администратора.

```python
class ExchangeModelViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError('Объект связан с другими записями')


class ProductViewSet(ExchangeModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
```

Для вывода производителя вместе с его товарами реализован вложенный сериализатор (связь 1:M).

```python
class ManufacturerProductsSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Manufacturer
        fields = '__all__'
```

Для связи M:N реализован LotNestedSerializer, который возвращает партию вместе с товарами, позициями партии, брокером и торговой сессией.

```python
class LotNestedSerializer(serializers.ModelSerializer):
    broker = BrokerSerializer(read_only=True)
    session = TradingSessionSerializer(read_only=True)
    products = ProductSerializer(many=True, read_only=True)
    items = LotItemNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Lot
        fields = '__all__'
```

---

**Заключение договора и выплаты (services.py)**

При создании сделки стоимость рассчитывается по позициям партии. Комиссия брокера составляет 10% от стоимости товаров. В данной реализации комиссия является отдельной выплатой биржи. При предоплате расчёт фиксируется в день заключения договора, иначе — в день отгрузки. Фрагмент функции create_deal:

```python
payment_date = signed_on if lot.prepayment else shipped_on

deal = Deal.objects.create(lot=lot, contract_number=contract_number, signed_on=signed_on, shipped_on=shipped_on, total_amount=total)
commission = (total * Decimal('0.10')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
BrokerPayment.objects.create(deal=deal, amount=commission, due_on=payment_date, paid_on=payment_date)

for manufacturer_id, amount in amounts.items():
    ManufacturerPayment.objects.create(deal=deal, manufacturer_id=manufacturer_id, amount=amount, due_on=payment_date, paid_on=payment_date)
```

Также реализованы отгрузка партии и ежемесячные взносы. Повторное заключение сделки и повторная оплата взноса через API запрещены. Денежные операции являются записями в базе данных, реальные переводы не выполняются.

---

**Аналитические запросы (analytics.py)**

Для получения количества товаров по видам используется фильтрация по дате торгов, группировка и суммирование количества. Разные единицы измерения учитываются отдельно.

```python
result = LotItem.objects.filter(lot__session__trading_on__lte=end_date).values('product__type_id', 'product__type__name', 'product__unit_id', 'product__unit__symbol').annotate(total_quantity=Sum('quantity')).order_by('product__type__name')
```

Для определения просроченных товаров сравнивается дата отгрузки с датой производства, к которой прибавляется срок хранения. Зарплата брокера рассчитывается как комиссия по заключённым за месяц сделкам за вычетом фиксированного взноса.

## Эндпоинты

### Практика 3.2

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/war/warriors/` | — | Список воинов |
| POST | `/war/profession/create/` | title, description | Созданная профессия |
| POST | `/war/profession/generic_create/` | title, description | Созданная профессия |
| GET, POST | `/war/skills/` | POST: title | Список или созданный навык |
| GET | `/war/warriors/list/` | — | Список воинов |
| GET | `/war/warriors/professions/` | — | Воины и профессии |
| GET | `/war/warriors/skills/` | — | Воины и навыки |
| POST | `/war/warriors/create/` | race, name, level, profession (необязательно) | Созданный воин |
| GET | `/war/warriors/{id}/` | ID воина | Воин, профессия и навыки |
| PUT, PATCH | `/war/warriors/{id}/update/` | ID, изменяемые поля воина | Изменённый воин |
| DELETE | `/war/warriors/{id}/delete/` | ID воина | 204 No Content |

### Основные эндпоинты биржи

Для строк с полным CRUD по адресу `/api/exchange/<ресурс>/` доступны GET (список) и POST (создание), а по адресу `/api/exchange/<ресурс>/{id}/` — GET, PUT, PATCH и DELETE. В PUT передаются все обязательные изменяемые поля, в PATCH — только изменяемые поля. Ответом является JSON со списком или объектом, при удалении — 204 без тела.

| Метод | URL (ресурс) | Параметры POST / PUT / PATCH | Ответ |
|---|---|---|---|
| GET | `/api/exchange/` | — | Ссылки на основные ресурсы |
| CRUD | `/api/exchange/offices/` | name, address | Конторы |
| CRUD | `/api/exchange/brokers/` | office, full_name, monthly_fee, user (необязательно) | Брокеры |
| CRUD | `/api/exchange/sessions/` | session_number, trading_on, status | Торговые сессии |
| CRUD | `/api/exchange/product-types/` | name, description | Виды товаров |
| CRUD | `/api/exchange/units/` | name, symbol | Единицы измерения |
| CRUD | `/api/exchange/manufacturers/` | name, inn, address | Производители |
| CRUD | `/api/exchange/products/` | code, name, type, manufacturer, unit, produced_on, shelf_life_days | Товары |
| CRUD | `/api/exchange/lots/` | lot_number, session, broker, prepayment | Партии |
| CRUD | `/api/exchange/lot-items/` | lot, product, quantity, unit_price | Позиции партий |
| GET, POST | `/api/exchange/deals/` | POST: lot, contract_number, signed_on, shipped_on (необязательно) | Сделки / новая сделка |
| GET | `/api/exchange/deals/{id}/` | ID сделки | Сделка |
| POST | `/api/exchange/deals/{id}/ship/` | ID, shipped_on | Сделка после отгрузки |
| GET, POST | `/api/exchange/contributions/` | POST: broker, period_month | Взносы / новый взнос |
| GET | `/api/exchange/contributions/{id}/` | ID взноса | Взнос |
| POST | `/api/exchange/contributions/{id}/pay/` | ID, paid_on | Оплаченный взнос |
| GET | `/api/exchange/broker-payments/`, `/api/exchange/broker-payments/{id}/` | ID для отдельной записи | Выплаты брокерам |
| GET | `/api/exchange/manufacturer-payments/`, `/api/exchange/manufacturer-payments/{id}/` | ID для отдельной записи | Выплаты производителям |
| GET | `/api/exchange/manufacturers/{id}/products/` | ID производителя | Производитель с товарами (1:M) |
| GET | `/api/exchange/lots/{id}/details/` | ID партии | Партия с товарами (M:N) |

Финансовые записи создаются через соответствующие операции, а не изменяются произвольно. Для проданной партии изменение состава через API запрещено.

### Аналитика и отчёт

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/api/exchange/analytics/product-quantity/` | date | Количество по видам товаров и единицам |
| GET | `/api/exchange/analytics/top-manufacturer/` | start_date, end_date | Производитель и выручка |
| GET | `/api/exchange/analytics/unlisted-products/` | office_id | Товары, не выставлявшиеся конторой |
| GET | `/api/exchange/analytics/expired-products/` | — | Просроченные товары, партии и брокеры |
| GET | `/api/exchange/analytics/broker-salary/` | office_id, month (первый день месяца) | Зарплаты брокеров |
| GET | `/api/exchange/reports/latest-trading/` | — | Отчёт по последней закрытой сессии |

### Регистрация и авторизация (Djoser)

В `hotels/urls.py` подключены `djoser.urls` и `djoser.urls.authtoken`. В настройках DRF используются TokenAuthentication и SessionAuthentication. Основные используемые эндпоинты Djoser:

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET | `/auth/users/` | — | Список доступных пользователей |
| POST | `/auth/users/` | username, email, password | Созданный пользователь (201) |
| POST | `/auth/token/login/` | username, password | auth_token (200) |
| GET | `/auth/users/me/` | Заголовок Authorization: Token … | Текущий пользователь (200) |
| POST | `/auth/token/logout/` | Заголовок Authorization: Token … | 204 No Content |

После выхода токен удаляется. Без действующего токена запрос текущего пользователя возвращает 401, а обычный авторизованный пользователь при обращении к API биржи получает 403.

## Примеры запросов и результаты

| Запрос GET | Результат |
|---|---|
| `/api/exchange/analytics/product-quantity/?date=2026-11-30` | Пшеница — 6000 кг, сахар — 3000 кг, мука — 2400 кг, масло — 2500 л |
| `/api/exchange/analytics/top-manufacturer/?start_date=2026-11-01&end_date=2026-11-30` | Южный агрокомплекс, 380500 руб. |
| `/api/exchange/analytics/unlisted-products/?office_id=1` | P005 (масло), P006 (мука) |
| `/api/exchange/analytics/expired-products/` | Мука P004, партии L003 и L006 |
| `/api/exchange/analytics/broker-salary/?office_id=1&month=2026-11-01` | Иванов — 15700 руб., Петров — 10400 руб. |
| `/api/exchange/reports/latest-trading/` | T003 от 25.11.2026, 2 партии, 4 наименования, 4800 кг и 500 л |

Все шесть запросов вернули статус 200. Также проверены создание, получение, изменение и удаление объектов, вложенные запросы, авторизация, расчёт сделок и выплаты. При неверных параметрах API возвращает ошибки 400 или 404.

## Скриншоты

---

**Главная страница API биржи**

![API](img/api.png)

---

**Список товаров**

![Товары](img/products.png)

---

**Производитель и его товары (1:M)**

![Производитель](img/manufacturer.png)

---

**Количество товаров по видам**

![Количество товаров](img/query1.png)

---

**Зарплаты брокеров**

![Зарплаты](img/query5.png)

---

**Список пользователей Djoser**

![Пользователи](img/auth.png)

## Вывод

В ходе лабораторной работы была реализована серверная часть приложения товарно-сырьевой биржи с использованием Django, Django REST Framework и PostgreSQL. Созданы модели данных, сериализаторы и CRUD-эндпоинты, реализованы вложенные запросы, регистрация и авторизация по токенам. Также выполнены пять аналитических запросов и отчёт по последним торгам. Проведённые проверки показали, что реализованные операции работают корректно.
