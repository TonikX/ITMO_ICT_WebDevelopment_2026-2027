# Лабораторная работа 2. Простой сайт на Django

**Студент:** Андреевский Иван<br>
**Группа:** К3339

**Цель:** разработать сайт для бронирования номеров на Django с использованием PostgreSQL и шаблонов Jinja2.

**Вариант 1. Список отелей.** Пользователь выбирает номер, оформляет бронь и оставляет отзыв. Администратор заселяет и выселяет гостей, а также просматривает список постояльцев за последний месяц.

---

## Модель данных

В одном отеле может быть несколько номеров. Каждое бронирование и каждый отзыв связаны с конкретным номером и пользователем.

| Модель | Данные |
|---|---|
| `Hotel` | Название, владелец, адрес и описание отеля |
| `Room` | Отель, тип номера, цена за ночь, вместимость и удобства |
| `User` | Логин, электронная почта, хеш пароля и права доступа |
| `Booking` | Гость, номер, плановые даты заезда и выезда, статус и фактическое время заселения и выселения |
| `Review` | Автор, номер, период проживания, комментарий и оценка от 1 до 10 |

---

## 1. Регистрация и вход

Пользователь указывает логин, почту и пароль. Представление `register_view` проверяет форму и после регистрации автоматически выполняет вход. Для повторного входа используется форма `login.html`. Выйти из аккаунта можно через кнопку в меню.

### views.py

```python
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('hotel_list')
    else:
        form = RegisterForm()

    return render(request, 'hotels/register.html', {'form': form})
```

### register.html

```html
<form method="post">
    {{ csrf_input }}

    {{ form.as_p() }}

    <button type="submit">Зарегистрироваться</button>
</form>
```

![Регистрация пользователя](images/register.png)

---

## 2. Каталог отелей

В каталоге можно найти отель по названию или адресу и задать минимальную вместимость и максимальную цену номера. Если заданы оба фильтра, в отеле должен быть хотя бы один номер, который подходит по обоим условиям.

Представление `hotel_list` разбивает результат на страницы по пять отелей. При переходе между страницами параметры поиска сохраняются.

### views.py

```python
params = request.GET.copy()
params.pop('page', None)

paginator = Paginator(hotels, 5)
page = request.GET.get('page')
hotels = paginator.get_page(page)

return render(request, 'hotels/hotel_list.html', {
    'hotels': hotels,
    'search': search,
    'capacity': capacity,
    'max_price': max_price,
    'filter_query': params.urlencode(),
})
```

### hotel_list.html

```html
<h4>{{ room.room_type }}</h4>

<p>Цена: {{ room.price }} руб. за ночь</p>
<p>Вместимость: {{ room.capacity }} чел.</p>
<p>Удобства: {{ room.amenities }}</p>
```

![Каталог отелей с поиском и фильтрами](images/catalog.png)

---

## 3. Бронирование и отзывы

В форме `book_room.html` гость выбирает даты заезда и выезда. Если даты пересекаются с действующей бронью этого номера, форма сообщает об ошибке.

На странице «Мои бронирования» пользователь видит только свои записи. До заселения он может изменить даты в `edit_booking.html` или отменить бронь. Страница `booking_confirm_delete.html` запрашивает подтверждение, а удаление выполняется по POST-запросу.

### views.py

```python
class MyBookingsView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'hotels/my_bookings.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related(
            'room', 'room__hotel'
        ).order_by('-check_in')
```

В форме `add_review.html` пользователь указывает период проживания, оценку от 1 до 10 и текст отзыва. В `add_review` вызов `save(commit=False)` позволяет указать автора и номер перед сохранением отзыва.

```python
if request.method == 'POST' and form.is_valid():
    review = form.save(commit=False)
    review.room = room
    review.user = request.user
    review.save()
```

---

## 4. Заселение и выселение

В Django Admin администратор управляет отелями, номерами, бронированиями и отзывами. В списке бронирований можно выбрать гостей и выполнить одно из двух действий.

### admin.py

```python
@admin.action(description='Заселить выбранных гостей', permissions=['change'])
def check_in_guests(self, request, queryset):
    self._transition(request, queryset, 'check_in')

@admin.action(description='Выселить выбранных гостей', permissions=['change'])
def check_out_guests(self, request, queryset):
    self._transition(request, queryset, 'check_out')
```

![Действия с бронированиями в Django Admin](images/admin.png)

На сайте сотрудник видит список бронирований в `staff_bookings.html`. Для заселения и выселения требуется разрешение `hotels.change_booking`. Оба интерфейса вызывают `transition_stay`, которая меняет статус брони и сохраняет фактическое время заезда или выезда.

![Управление проживанием на сайте](images/staff.png)

---

## 5. Постояльцы за последний месяц

В `guest_report.html` сотрудник выбирает отель и видит таблицу постояльцев. Представление `guest_report` учитывает фактические даты проживания. Например, если гость заселился до начала периода и выехал в его середине, он попадёт в таблицу. Бронь без заселения в неё не попадёт.

### views.py

```python
@staff_member_required(login_url='login')
def guest_report(request):
    start, end = report_period()
    bookings = Booking.objects.filter(
        checked_in_at__lte=end,
    ).filter(
        Q(checked_out_at__gte=start) | Q(checked_out_at__isnull=True)
    ).exclude(checked_in_at__isnull=True).select_related('user', 'room__hotel').order_by('room__hotel__name', 'checked_in_at', 'pk')
```

![Таблица постояльцев за последний месяц](images/report.png)

---

## Вывод

Реализован сайт бронирования номеров на Django. Права гостя и сотрудника разделены. Отдельное хранение плановых и фактических дат позволяет составить отчёт о проживании гостей за месяц.
