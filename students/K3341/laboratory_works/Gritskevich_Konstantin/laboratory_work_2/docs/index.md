# Лабораторная работа № 2. Сайт туристической фирмы

Грицкевич Константин Олегович, K3341. [Вариант 4](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab2/assignment/).

По моему варианту нужно было сделать сайт туристической фирмы. На сайте клиент выбирает тур и бронирует места, а администратор подтверждает заявку. По подтвержденным заявкам я составил таблицу продаж по странам.

## Модель данных

Данные хранятся в PostgreSQL. Для учетных записей я взял стандартную модель `User` из Django. В `tours/models.py` добавил три модели для туров, заявок и отзывов.

| Модель | Что хранит |
|---|---|
| Tour | Название, агентство, страну и город, описание, начало и конец тура, стоимость места, условия оплаты, вместимость и адрес обложки |
| User | Учетную запись, имя, электронную почту и права доступа |
| Reservation | Ссылки на тур и клиента, число мест, стоимость, статус, телефон, пожелания и время создания и изменения |
| Review | Ссылки на автора и тур, копию дат тура на момент публикации, текст, оценку от 1 до 10 и дату публикации |

Один пользователь может забронировать несколько туров, а на один тур могут записаться разные люди. Поэтому число мест, стоимость и статус я храню в отдельной записи `Reservation`. Поля `user` и `tour` связывают ее с клиентом и туром. На один тур у клиента может быть только одна активная заявка.

## Представления и шаблоны

В `tours/urls.py` каждому адресу соответствует функция из `tours/views.py`. Для страниц сайта я использовал Jinja2. Общую шапку и меню вынес в `base.html`, а таблицу заявок из личного кабинета и панели администратора в `bookings.html`.

| Страница | Представления | Шаблоны |
|---|---|---|
| Каталог и карточка тура | `tour_list`, `tour_detail` | `tour_list.html`, `tour_detail.html` |
| Регистрация и вход | `user_register`, `user_login` | `register.html`, `login.html` |
| Заявка и отзыв | `create_reservation`, `add_review` | Обе формы находятся в `tour_detail.html` |
| Личный кабинет | `user_dashboard`, `update_reservation`, `delete_reservation` | `user_dashboard.html`, `reservation_form.html`, `reservation_confirm_delete.html` |
| Обработка заявок | `admin_reservations`, `admin_approve_reservation`, `admin_reject_reservation` | `admin_reservations.html`, `bookings.html` |
| Управление турами | `tour_create`, `tour_update`, `tour_delete` | `tour_form.html`, `tour_confirm_delete.html` |
| Продажи | `sales_by_country` | `sales_by_country.html`, `bookings.html` |

### Каталог

В каталоге шесть туров. Я вывожу по три карточки на странице, чтобы на тестовых данных можно было проверить пагинацию. В `tour_list` сначала фильтрую и сортирую туры, затем передаю результат в `Paginator`. При переходе на вторую страницу сохраняются строка поиска, страна и порядок сортировки.

![Каталог из шести туров, первая страница с фильтрами и пагинацией](screens/catalog.jpg)

### Бронирование

Для примера я открыл тур на Байкал. Одно место стоит 85 000 ₽, поэтому при бронировании на двоих сумма составит 170 000 ₽. Клиент указывает количество мест, телефон и пожелания. Стоимость рассчитывает сервер.

![Карточка тура на Байкал с формой бронирования](screens/booking.jpg)

В `tour_detail.html` форма отправляет номер тура в адресе запроса. Имя пользователя вводить не нужно.

```html
<form action="{{ url('tours:create_reservation', tour.pk) }}" method="post">
    {{ csrf_input }}
    <div class="mb-3">
        <label class="form-label fw-semibold small">Количество человек</label>
        {{ reservation_form.seats }}
    </div>
    <div class="mb-3">
        <label class="form-label fw-semibold small">Контактный телефон</label>
        {{ reservation_form.customer_phone }}
    </div>
    <div class="mb-3">
        <label class="form-label fw-semibold small">Пожелания к туру</label>
        {{ reservation_form.notes }}
        {% if reservation_form.errors %}<div class="text-danger">{{ reservation_form.errors }}</div>{% endif %}
    </div>
    <button type="submit" class="btn btn-primary w-100 py-2 fw-semibold">
        Отправить заявку
    </button>
</form>
```

В `create_reservation` я беру пользователя из `request.user`. Если свободных мест меньше, чем указано в заявке, клиент остается на странице тура и видит ошибку. После успешного бронирования открывается личный кабинет.

```python
@login_required
@require_POST
@transaction.atomic
def create_reservation(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    form = ReservationForm(request.POST, instance=Reservation(tour=tour, user=request.user))
    if not form.is_valid():
        return tour_detail(request, pk, reservation_form=form)
    reservation = form.save()
    messages.success(request, f"Заявка №{reservation.pk} отправлена на подтверждение.")
    return redirect('tours:user_dashboard')
```

### Личный кабинет

После регистрации пользователь сразу входит на сайт. В разделе «Мои бронирования» можно изменить или отменить свою заявку. При изменении числа мест в подтвержденной заявке она снова попадает на рассмотрение.

![Заявки пользователя ivan_petrov с разными статусами](screens/dashboard.jpg)

Для проверки я вошел под логином `ivan_petrov`. В кабинете три заявки, но подтверждены только поездки в Дубай и Италию. Их стоимость в сумме составляет 230 000 + 290 000 = 520 000 ₽. Поездка в Японию пока не учитывается.

Отзыв можно оставить в карточке тура. Вместе с текстом и оценкой от 1 до 10 сохраняются автор и даты поездки. Я сохраняю даты отдельно, чтобы они остались в отзыве, даже если администратор изменит расписание.

### Подтверждение заявки

В Django-admin можно выделить несколько заявок и подтвердить их одним действием. На сайте администратор может обработать каждую заявку отдельно в разделе «Заявки».

В обоих случаях перед подтверждением я повторно проверяю число свободных мест. Например, если на последние два места поданы две заявки по два человека, подтвердить получится только одну. На время проверки и сохранения PostgreSQL блокирует строку тура с помощью `select_for_update()`.

![Список бронирований в Django-admin с фильтрами и массовыми действиями](screens/admin.jpg)

### Продажи по странам

Для отчета мне нужны три показателя по каждой стране. Число заявок считаю через `Count`, а число туристов и выручку через `Sum`. Так одна заявка на троих учитывается как одна продажа и три места.

```python
confirmed_sales = Reservation.objects.filter(status=Reservation.Status.CONFIRMED)

# Статистика по странам
country_stats = (
    confirmed_sales.values('tour__country')
    .annotate(
        total_orders=Count('id'),
        total_tourists=Sum('seats'),
        total_revenue=Sum('total_price'),
    )
    .order_by('-total_revenue')
)
```

В `sales_by_country.html` я вывожу по одной строке для каждой страны. Под сводкой находится список отдельных продаж.

```html
{% for item in country_stats %}
<tr><td>{{ item.tour__country }}</td><td>{{ item.total_orders }}</td><td>{{ item.total_tourists }}</td><td>{{ item.total_revenue|money }} ₽</td></tr>
{% else %}
<tr><td colspan="4" class="empty">Нет подтвержденных продаж</td></tr>
{% endfor %}
```

![Сводка и список проданных туров по странам](screens/sales.jpg)

В тестовых данных четыре подтвержденные заявки на девять человек. Сумма по четырем странам составила 1 234 000 ₽. Если подтвердить заявку на поездку в Японию за 285 000 ₽, в таблице будет пять стран, десять туристов и 1 519 000 ₽ выручки.

## Проверка

Я проверил доступ к `/sales-by-country/` по прямой ссылке. Гостя сайт перенаправляет на страницу входа, клиент получает HTTP 403, администратор видит таблицу.

Командой `python manage.py test` я запустил 22 теста на отдельной базе PostgreSQL. Среди них есть проверки на повторную заявку, изменение чужой брони и превышение вместимости при массовом подтверждении. Все 22 теста прошли.
