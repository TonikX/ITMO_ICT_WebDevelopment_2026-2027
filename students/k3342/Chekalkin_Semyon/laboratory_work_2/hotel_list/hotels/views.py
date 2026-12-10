from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Avg, F, Min, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from .forms import HotelFilterForm, ReservationForm, ReviewForm, SignUpForm
from .models import Hotel, Reservation, Review, Room, RoomType


class HomeView(TemplateView):
    """Главная: баннер с быстрым поиском, статистика, лучшие отели по отзывам."""
    template_name = 'hotels/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stats'] = {
            'hotels': Hotel.objects.count(),
            'rooms': Room.objects.count(),
            'reviews': Review.objects.count(),
            # SELECT AVG(rating) FROM review
            'avg_rating': Review.objects.aggregate(avg=Avg('rating'))['avg'],
        }
        # Топ-3 отеля по средней оценке отзывов.
        # Путь к оценке: hotel -> room_types -> rooms -> reservations -> review -> rating
        context['top_hotels'] = (
            Hotel.objects
            .annotate(
                avg_rating=Avg('room_types__rooms__reservations__review__rating'),
                min_price=Min('room_types__price'),
            )
            .filter(avg_rating__isnull=False)      # только отели, у которых есть отзывы
            .order_by('-avg_rating', 'name')[:3]   # [:3] -> LIMIT 3
        )
        context['guest_choices'] = range(1, 6)
        return context


class HotelListView(ListView):
    """Список отелей с поиском, фильтрами, сортировкой и пагинацией."""
    template_name = 'hotels/hotel_list.html'
    paginate_by = 6          # отелей на странице; в шаблоне появится page_obj

    def get_filter_form(self):
        # Форма создаётся один раз и используется и в get_queryset, и в шаблоне.
        # GET пустой -> несвязанная форма (без ошибок), иначе проверяем параметры.
        if not hasattr(self, '_filter_form'):
            self._filter_form = HotelFilterForm(self.request.GET or None)
        return self._filter_form

    def get_queryset(self):
        form = self.get_filter_form()
        form.is_valid()
        # cleaned_data есть только у связанной формы; в нём лишь корректные поля
        # (например, при guests=99 это поле просто не попадёт в фильтр)
        data = getattr(form, 'cleaned_data', {})

        queryset = Hotel.objects.all()

        # 1) Поиск по тексту: Q-объекты объединяются через | (ИЛИ).
        #    SQL: WHERE name ILIKE '%q%' OR address ILIKE '%q%' OR ...
        q = data.get('q')
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) | Q(address__icontains=q)
                | Q(owner__icontains=q) | Q(description__icontains=q)
            )

        # 2) Фильтры по типам номеров. Условия собираем через & (И) и передаём
        #    в ОДИН filter(): тогда все они относятся к ОДНОМУ типу номера
        #    (есть номер, который и дешевле X, и вмещает N гостей, и с удобством).
        #    Отдельные filter() подряд искали бы их в разных типах номеров.
        room_conditions = Q()
        if data.get('max_price') is not None:
            room_conditions &= Q(room_types__price__lte=data['max_price'])
        if data.get('guests'):
            room_conditions &= Q(room_types__capacity__gte=data['guests'])
        if data.get('amenity'):
            room_conditions &= Q(room_types__amenities=data['amenity'])
        if room_conditions:
            queryset = queryset.filter(room_conditions)

        # 3) Минимальная цена отеля «от N ₽» (среди подходящих типов номеров).
        #    SQL: SELECT hotel.*, MIN(room_type.price) ... GROUP BY hotel.id
        #    GROUP BY заодно убирает дубли отелей, появившиеся из-за JOIN.
        queryset = queryset.annotate(min_price=Min('room_types__price'))

        # 4) Сортировка
        sort = data.get('sort')
        if sort == 'price':
            queryset = queryset.order_by(F('min_price').asc(nulls_last=True), 'name')
        elif sort == '-price':
            queryset = queryset.order_by(F('min_price').desc(nulls_last=True), 'name')
        else:
            queryset = queryset.order_by('name')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = self.get_filter_form()
        # был ли применён хоть один фильтр (для кнопки «Сбросить»)
        context['is_filtered'] = any(
            v for k, v in self.request.GET.items() if k != 'page'
        )
        return context


class HotelDetailView(DetailView):
    model = Hotel
    template_name = 'hotels/hotel_detail.html'


class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'hotels/signup.html'
    success_url = reverse_lazy('hotels:hotel_list')

    def form_valid(self, form):
        # super().form_valid() сохраняет пользователя (self.object)
        # и возвращает redirect на success_url
        response = super().form_valid(form)
        # сразу входим под новым пользователем, чтобы не вводить пароль ещё раз
        login(self.request, self.object)
        messages.success(self.request, 'Вы зарегистрированы и вошли на сайт.')
        return response


# ---------- Бронирование ----------

class ReservationCreateView(LoginRequiredMixin, CreateView):
    """Новая бронь номера выбранного типа: /room-types/<room_type_pk>/book/"""
    form_class = ReservationForm
    template_name = 'hotels/reservation_form.html'
    success_url = reverse_lazy('hotels:my_reservations')

    def dispatch(self, request, *args, **kwargs):
        # тип номера из URL; если такого нет, то 404
        self.room_type = get_object_or_404(
            RoomType.objects.select_related('hotel'), pk=kwargs['room_type_pk'],
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        # передаём тип номера в __init__ формы, чтобы ограничить список номеров
        kwargs = super().get_form_kwargs()
        kwargs['room_type'] = self.room_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_type'] = self.room_type
        return context

    def form_valid(self, form):
        # пользователя берём из сессии, а не из формы: забронировать «за другого» нельзя
        form.instance.user = self.request.user
        messages.success(self.request, 'Бронь создана.')
        return super().form_valid(form)


class MyReservationsView(LoginRequiredMixin, ListView):
    """Все брони текущего пользователя."""
    template_name = 'hotels/my_reservations.html'
    paginate_by = 10

    def get_queryset(self):
        # SELECT ... FROM reservation JOIN room JOIN room_type JOIN hotel WHERE user_id = <я>
        return (
            Reservation.objects
            .filter(user=self.request.user)
            # 'review': сразу узнаём, есть ли отзыв (LEFT JOIN), без запроса на каждую строку
            .select_related('room__room_type__hotel', 'review')
        )


class ReservationUpdateView(LoginRequiredMixin, UpdateView):
    """Изменение своей брони (только в статусе «Забронирован»)."""
    form_class = ReservationForm
    template_name = 'hotels/reservation_form.html'
    success_url = reverse_lazy('hotels:my_reservations')

    def get_queryset(self):
        # Ищем только среди СВОИХ броней в статусе booked
        # Чужой или уже заселённой брони тут нет, поэтому UpdateView вернёт 404
        return Reservation.objects.filter(
            user=self.request.user, status=Reservation.Status.BOOKED,
        ).select_related('room__room_type__hotel')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['room_type'] = self.object.room.room_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_type'] = self.object.room.room_type
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Бронь изменена.')
        return super().form_valid(form)


class ReservationCancelView(LoginRequiredMixin, View):
    """Отмена брони = «мягкое удаление»: строка остаётся, статус -> cancelled."""
    http_method_names = ['post']   # только POST, как у выхода

    def post(self, request, pk):
        reservation = get_object_or_404(
            Reservation, pk=pk, user=request.user, status=Reservation.Status.BOOKED,
        )
        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=['status'])
        messages.success(request, 'Бронь отменена.')
        return redirect('hotels:my_reservations')


# ---------- Права: только для администраторов ----------

class StaffRequiredMixin(UserPassesTestMixin):
    """Пускает только администраторов (is_staff).
    Гостя отправит на вход, обычному пользователю вернёт 403 «Доступ запрещён».
    Это СЕРВЕРНАЯ защита: спрятать кнопку в шаблоне недостаточно,
    адрес можно набрать вручную."""

    def test_func(self):
        return self.request.user.is_staff


def redirect_back(request, fallback):
    """Вернуться на страницу, с которой пришёл запрос (поле next из формы),
    чтобы сохранились фильтры. Чужие адреса (другой сайт) не принимаем."""
    next_url = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)


# ---------- Управление бронями (админ на сайте) ----------

class StaffReservationListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    """Все брони всех пользователей: поиск по гостю/номеру, фильтр по статусу и отелю."""
    template_name = 'hotels/staff_reservations.html'
    paginate_by = 10

    def get_filters(self):
        q = self.request.GET.get('q', '').strip()
        status = self.request.GET.get('status', '')
        if status not in Reservation.Status.values:   # мусор -> «все статусы»
            status = ''
        try:
            hotel_id = int(self.request.GET.get('hotel', ''))
        except ValueError:
            hotel_id = None
        return q, status, hotel_id

    def get_queryset(self):
        q, status, hotel_id = self.get_filters()
        queryset = (
            Reservation.objects
            .select_related('user', 'room__room_type__hotel')
            .order_by('-check_in_date')
        )
        if q:
            # поиск гостя по логину, имени, фамилии или по номеру комнаты
            queryset = queryset.filter(
                Q(user__username__icontains=q) | Q(user__first_name__icontains=q)
                | Q(user__last_name__icontains=q) | Q(room__room_number__iexact=q)
            )
        if status:
            queryset = queryset.filter(status=status)
        if hotel_id:
            queryset = queryset.filter(room__room_type__hotel_id=hotel_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['q'], context['selected_status'], context['selected_hotel'] = self.get_filters()
        context['statuses'] = Reservation.Status.choices   # [('booked', 'Забронирован'), ...]
        context['hotels'] = Hotel.objects.all()
        return context


class ReservationStatusView(LoginRequiredMixin, StaffRequiredMixin, View):
    """Смена статуса брони администратором прямо на сайте (только POST).
    /reservations/<pk>/status/<action>/, где action: check_in / check_out / cancel."""
    http_method_names = ['post']

    # Разрешённые переходы: действие -> (из какого статуса, в какой, сообщение)
    TRANSITIONS = {
        'check_in': (Reservation.Status.BOOKED, Reservation.Status.CHECKED_IN, 'Гость заселён.'),
        'check_out': (Reservation.Status.CHECKED_IN, Reservation.Status.CHECKED_OUT, 'Гость выселен.'),
        'cancel': (Reservation.Status.BOOKED, Reservation.Status.CANCELLED, 'Бронь отменена.'),
    }

    def post(self, request, pk, action):
        if action not in self.TRANSITIONS:
            raise Http404('Неизвестное действие')
        from_status, to_status, message = self.TRANSITIONS[action]
        # Бронь ищем сразу с нужным исходным статусом: нельзя, например,
        # «выселить» того, кто ещё не заселён, или «заселить» отменённую бронь.
        reservation = get_object_or_404(Reservation, pk=pk, status=from_status)
        reservation.status = to_status
        reservation.save(update_fields=['status'])
        messages.success(request, f'{message} {reservation.user.username}, номер №{reservation.room.room_number}.')
        return redirect_back(request, 'hotels:staff_reservations')


class ReviewDeleteView(LoginRequiredMixin, StaffRequiredMixin, View):
    """Модерация: администратор удаляет отзыв (только POST)."""
    http_method_names = ['post']

    def post(self, request, pk):
        review = get_object_or_404(
            Review.objects.select_related('reservation__room__room_type'), pk=pk,
        )
        room_type = review.reservation.room.room_type
        review.delete()
        messages.success(request, 'Отзыв удалён.')
        return redirect(reverse('hotels:hotel_detail', args=[room_type.hotel_id])
                        + f'#room-type-{room_type.pk}')


# ---------- Постояльцы (только для администраторов) ----------

class GuestListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    """Таблица постояльцев за последние 30 дней.
    Постоялец = бронь со статусом «Заселён» или «Выселен»,
    период проживания которой пересекается с последними 30 днями."""
    template_name = 'hotels/guests.html'
    PERIOD_DAYS = 30
    paginate_by = 10

    def get_period(self):
        today = timezone.localdate()          # сегодня по Москве (TIME_ZONE)
        return today - timedelta(days=self.PERIOD_DAYS), today

    def get_selected_hotel(self):
        """id отеля из GET-параметра ?hotel=..., или None, если не выбран / мусор."""
        try:
            return int(self.request.GET.get('hotel', ''))
        except ValueError:
            return None

    def get_queryset(self):
        start, end = self.get_period()
        # Проживание пересекается с периодом [start, end], если
        # заехал не позже конца периода И выехал не раньше начала.
        # SQL: WHERE status IN (...) AND check_in_date <= end AND check_out_date >= start
        queryset = (
            Reservation.objects
            .filter(
                status__in=[Reservation.Status.CHECKED_IN, Reservation.Status.CHECKED_OUT],
                check_in_date__lte=end,
                check_out_date__gte=start,
            )
            .select_related('user', 'room__room_type__hotel')
            .order_by('-check_in_date')
        )
        hotel_id = self.get_selected_hotel()
        if hotel_id:
            queryset = queryset.filter(room__room_type__hotel_id=hotel_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['period_start'], context['period_end'] = self.get_period()
        context['hotels'] = Hotel.objects.all()          # для выпадающего фильтра
        context['selected_hotel'] = self.get_selected_hotel()
        # С пагинацией object_list в шаблоне — только текущая страница,
        # поэтому считаем по ВСЕМУ запросу self.object_list.
        # Число разных гостей (один человек мог жить несколько раз):
        # SELECT COUNT(DISTINCT user_id) ...; order_by() убирает сортировку,
        # иначе она попала бы в DISTINCT.
        context['unique_guests'] = (
            self.object_list.order_by().values('user').distinct().count()
        )
        return context


# ---------- Отзывы ----------

class ReviewCreateView(LoginRequiredMixin, CreateView):
    """Отзыв к своей брони после выселения: /reservations/<pk>/review/"""
    form_class = ReviewForm
    template_name = 'hotels/review_form.html'

    def dispatch(self, request, *args, **kwargs):
        # Наш dispatch выполняется РАНЬШЕ проверки LoginRequiredMixin,
        # поэтому гостя сначала отправляем на вход (иначе он получил бы 404).
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        # Бронь должна быть: моя + статус «Выселен» + без отзыва.
        # review__isnull=True  ~  LEFT JOIN review ... WHERE review.id IS NULL
        # Если хоть одно условие не выполнено, то 404.
        self.reservation = get_object_or_404(
            Reservation.objects.select_related('room__room_type__hotel'),
            pk=kwargs['pk'],
            user=request.user,
            status=Reservation.Status.CHECKED_OUT,
            review__isnull=True,
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        # Отдаём форме «заготовку» отзыва с уже привязанной бронью:
        # тогда при проверке формы отработает и Review.clean() из модели.
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = Review(reservation=self.reservation)
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reservation'] = self.reservation
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Спасибо за отзыв!')
        return super().form_valid(form)

    def get_success_url(self):
        # на страницу отеля, к карточке этого типа номера (#якорь)
        room_type = self.reservation.room.room_type
        return (reverse('hotels:hotel_detail', args=[room_type.hotel.pk])
                + f'#room-type-{room_type.pk}')
