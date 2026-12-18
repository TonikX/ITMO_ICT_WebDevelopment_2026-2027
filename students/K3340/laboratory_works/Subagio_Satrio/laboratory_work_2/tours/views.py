"""Представления приложения tours.

Реализованы оба подхода, требуемых практиками 2.1–2.2:
  * FBV (функции) — регистрация, список туров с пагинацией и фильтрацией,
    отчёт «проданные туры по странам»;
  * CBV (классы) — детальная страница, создание/редактирование/удаление
    бронирования, создание отзыва.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from .forms import RegisterForm, ReservationForm, ReviewForm
from .models import Reservation, Review, Tour


# --------------------------------------------------------------- регистрация
def register(request):
    """FBV. Регистрация нового пользователя с дополнительными полями."""
    if request.user.is_authenticated:
        return redirect('tour_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(
                request,
                f'Пользователь {user.username} успешно зарегистрирован. '
                f'Теперь можно войти.',
            )
            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'tours/register.html', {'form': form})


# ------------------------------------------------------------ список туров
def tour_list(request):
    """FBV. Список туров с пагинацией, фильтрацией и поиском.

    Query-параметры:
        q         — поиск по названию, агентству и описанию;
        country   — фильтр по стране;
        date_from — туры, начинающиеся не раньше указанной даты;
        page      — номер страницы пагинации.
    """
    tours = Tour.objects.all()

    query = request.GET.get('q', '').strip()
    country = request.GET.get('country', '').strip()
    date_from = request.GET.get('date_from', '').strip()

    if query:
        tours = tours.filter(
            Q(name__icontains=query)
            | Q(agency__icontains=query)
            | Q(description__icontains=query)
        )
    if country:
        tours = tours.filter(country=country)
    if date_from:
        tours = tours.filter(start_date__gte=date_from)

    # Пагинация: по 6 туров на страницу.
    from django.core.paginator import Paginator

    paginator = Paginator(tours, 6)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'tour_list': page_obj.object_list,
        'countries': Tour.COUNTRY_CHOICES,
        'query': query,
        'selected_country': country,
        'date_from': date_from,
        'total_count': tours.count(),
    }
    return render(request, 'tours/tour_list.html', context)


# ------------------------------------------------------------ детальная
class TourDetail(LoginRequiredMixin, DetailView):
    """CBV. Детальная страница тура: описание + отзывы + брони пользователя."""

    model = Tour
    template_name = 'tours/tour_detail.html'
    context_object_name = 'tour'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tour = self.object

        context['reviews'] = tour.reviews.select_related('author').all()
        context['avg_rating'] = tour.reviews.aggregate(
            avg=Sum('rating'))['avg']
        if context['avg_rating'] is not None:
            context['avg_rating'] = round(
                context['avg_rating'] / tour.reviews.count(), 1
            )
        context['reviews_count'] = tour.reviews.count()

        # Бронирования текущего пользователя по этому туру.
        if self.request.user.is_authenticated:
            context['my_reservation'] = tour.reservations.filter(
                user=self.request.user
            ).first()
        else:
            context['my_reservation'] = None

        return context


# ------------------------------------------------------- бронирование тура
class ReservationCreate(LoginRequiredMixin, CreateView):
    """CBV. Создание бронирования. Пользователь и тур подставляются во view."""

    model = Reservation
    form_class = ReservationForm
    template_name = 'tours/reservation_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.tour = get_object_or_404(Tour, pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['tour'] = self.tour
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tour'] = self.tour
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.tour = self.tour
        messages.success(self.request, 'Бронирование создано и ожидает подтверждения.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('tour_detail', kwargs={'pk': self.tour.pk})


class ReservationUpdate(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """CBV. Редактирование бронирования — только владелец записи."""

    model = Reservation
    form_class = ReservationForm
    template_name = 'tours/reservation_form.html'

    def test_func(self):
        reservation = self.get_object()
        return reservation.user == self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tour'] = self.object.tour
        return context

    def get_success_url(self):
        return reverse_lazy('tour_detail', kwargs={'pk': self.object.tour.pk})


class ReservationDelete(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """CBV. Удаление бронирования — только владелец записи."""

    model = Reservation
    template_name = 'tours/reservation_confirm_delete.html'
    context_object_name = 'reservation'

    def test_func(self):
        reservation = self.get_object()
        return reservation.user == self.request.user

    def get_success_url(self):
        messages.info(self.request, 'Бронирование удалено.')
        return reverse_lazy('my_reservations')


@login_required
def my_reservations(request):
    """FBV. Список бронирований текущего пользователя."""
    reservations = Reservation.objects.filter(
        user=request.user
    ).select_related('tour')
    return render(
        request,
        'tours/my_reservations.html',
        {'reservations': reservations},
    )


# ---------------------------------------------------------------- отзывы
class ReviewCreate(LoginRequiredMixin, CreateView):
    """CBV. Создание отзыва к туру с рейтингом 1–10."""

    model = Review
    form_class = ReviewForm
    template_name = 'tours/review_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.tour = get_object_or_404(Tour, pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tour'] = self.tour
        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.tour = self.tour
        messages.success(self.request, 'Отзыв добавлен.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('tour_detail', kwargs={'pk': self.tour.pk})


# ------------------------------------------- отчёт: проданные туры по странам
@login_required
def sold_tours(request):
    """FBV. Отчёт «все проданные туры по странам» — только для сотрудников.

    Аналитический запрос: группировка подтверждённых бронирований по стране
    тура с подсчётом количества броней, туристов и суммы.
    """
    if not request.user.is_staff:
        messages.error(request, 'Доступ к отчёту есть только у сотрудников.')
        return redirect('tour_list')

    rows = (
        Tour.objects
        .filter(reservations__status='confirmed')
        .values('country')
        .annotate(
            tours_count=Count('id', distinct=True),
            reservations_count=Count('reservations', distinct=True),
            tourists=Sum('reservations__people_count'),
            revenue=Sum('price'),
        )
        .order_by('-reservations_count')
    )

    # Подставляем человекочитаемое название страны.
    country_titles = dict(Tour.COUNTRY_CHOICES)
    for row in rows:
        row['country_title'] = country_titles.get(row['country'], row['country'])

    totals = {
        'reservations': sum(r['reservations_count'] for r in rows),
        'tourists': sum(r['tourists'] or 0 for r in rows),
        'revenue': sum(r['revenue'] or 0 for r in rows),
    }

    return render(
        request,
        'tours/sold_tours.html',
        {'rows': rows, 'totals': totals},
    )
