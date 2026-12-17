from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from functools import wraps
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Sum, Count, Q
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .models import Tour, Reservation, Review
from .forms import UserRegistrationForm, ReservationForm, ReviewForm, TourForm


def staff_required(view):
    @never_cache
    @login_required
    @wraps(view)
    def protected(request, *args, **kwargs):
        if not (request.user.is_staff or request.user.is_superuser):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return protected


def tour_list(request):
    """Каталог туров с фильтрацией и поиском."""
    query = request.GET.get('q', '').strip()
    country_filter = request.GET.get('country', '').strip()
    sort = request.GET.get('sort', 'start_date')

    tours = Tour.objects.all()

    if query:
        tours = tours.filter(
            Q(title__icontains=query) | Q(description__icontains=query) |
            Q(city__icontains=query) | Q(country__icontains=query) | Q(agency__icontains=query)
        )
    if country_filter:
        tours = tours.filter(country=country_filter)

    valid_sorts = {'start_date': 'start_date', 'price_asc': 'price', 'price_desc': '-price', 'title': 'title'}
    tours = tours.order_by(valid_sorts.get(sort, 'start_date'), 'pk')
    filters = request.GET.copy()
    filters.pop('page', None)

    countries = Tour.objects.values_list('country', flat=True).distinct().order_by('country')

    return render(request, 'tours/tour_list.html', {
        'tours': Paginator(tours, 3).get_page(request.GET.get('page')),
        'filters': filters.urlencode(),
        'countries': countries,
        'current_country': country_filter,
        'query': query,
        'sort': sort,
    })


def tour_detail(request, pk, reservation_form=None, review_form=None):
    """Детальная информация о туре, отзывы и формы."""
    tour = get_object_or_404(Tour, pk=pk)
    reviews = tour.reviews.all().select_related('author')
    reservation_form = reservation_form or ReservationForm()
    review_form = review_form or ReviewForm()

    user_reservation = None
    if request.user.is_authenticated:
        user_reservation = Reservation.objects.filter(tour=tour, user=request.user).exclude(status=Reservation.Status.CANCELLED).first()

    return render(request, 'tours/tour_detail.html', {
        'tour': tour,
        'reviews': reviews,
        'reservation_form': reservation_form,
        'review_form': review_form,
        'user_reservation': user_reservation,
    })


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


@login_required
@transaction.atomic
def update_reservation(request, pk):
    reservation = get_object_or_404(Reservation.objects.select_for_update(), pk=pk, user=request.user)
    if reservation.status == Reservation.Status.CANCELLED:
        messages.info(request, "Эта заявка отменена. Создайте новую в карточке тура.")
        return redirect('tours:user_dashboard')
    form = ReservationForm(request.POST if request.method == 'POST' else None, instance=reservation)
    if request.method == 'POST':
        if 'seats' in form.changed_data and reservation.status == Reservation.Status.CONFIRMED:
            reservation.status = Reservation.Status.PENDING
        if form.is_valid():
            form.save()
            messages.success(request, f"Бронирование №{pk} обновлено. {reservation.get_status_display()}.")
            return redirect('tours:user_dashboard')
    return render(request, 'tours/reservation_form.html', {'form': form, 'reservation': reservation})


@login_required
def delete_reservation(request, pk):
    """Удаление / отмена своего бронирования."""
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)

    if request.method == 'POST':
        res_id = reservation.id
        reservation.delete()
        messages.info(request, f"Бронирование #{res_id} было успешно удалено/отменено.")
        return redirect('tours:user_dashboard')

    return render(request, 'tours/reservation_confirm_delete.html', {
        'reservation': reservation,
    })


@login_required
@require_POST
def add_review(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    form = ReviewForm(request.POST, instance=Review(tour=tour, author=request.user))
    if not form.is_valid():
        return tour_detail(request, pk, review_form=form)
    form.save()
    messages.success(request, "Ваш отзыв успешно опубликован!")
    return redirect('tours:tour_detail', pk=pk)


@login_required
def user_dashboard(request):
    """Личный кабинет пользователя с его бронированиями."""
    reservations = Reservation.objects.filter(user=request.user).select_related('tour')
    total_spent = reservations.filter(status=Reservation.Status.CONFIRMED).aggregate(Sum('total_price'))['total_price__sum'] or 0

    return render(request, 'tours/user_dashboard.html', {
        'reservations': reservations,
        'total_spent': total_spent,
    })


@staff_required
def sales_by_country(request):
    """
    Таблица всех проданных (подтвержденных) туров по странам.
    Обязательное аналитическое требование варианта №4.
    """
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

    # Список всех проданных туров с деталями
    sold_reservations = (
        confirmed_sales.select_related('tour', 'user')
        .order_by('tour__country', '-created_at')
    )

    total_summary = confirmed_sales.aggregate(
        all_orders=Count('id'),
        all_tourists=Sum('seats'),
        all_revenue=Sum('total_price'),
    )

    return render(request, 'tours/sales_by_country.html', {
        'country_stats': country_stats,
        'sold_reservations': sold_reservations,
        'total_summary': total_summary,
    })


# ==========================================
# Функционал Администратора в клиенте (is_staff)
# ==========================================

@staff_required
def admin_reservations(request):
    """Панель управления всеми бронированиями клиентов для персонала."""
    status_filter = request.GET.get('status', '')
    reservations = Reservation.objects.select_related('tour', 'user').order_by('-created_at')

    if status_filter not in Reservation.Status.values:
        status_filter = ''
    if status_filter:
        reservations = reservations.filter(status=status_filter)

    return render(request, 'tours/admin_reservations.html', {
        'reservations': reservations,
        'current_status': status_filter,
    })


def set_reservation_status(request, pk, status):
    reservation = get_object_or_404(Reservation, pk=pk)
    try:
        reservation.change_status(status)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, f"Заявка №{pk} - {status.label}.")
    response = redirect('tours:admin_reservations')
    current = request.POST.get('status')
    if current in Reservation.Status.values:
        response['Location'] += f'?status={current}'
    return response


@staff_required
@require_POST
def admin_approve_reservation(request, pk):
    return set_reservation_status(request, pk, Reservation.Status.CONFIRMED)


@staff_required
@require_POST
def admin_reject_reservation(request, pk):
    return set_reservation_status(request, pk, Reservation.Status.CANCELLED)


@staff_required
def tour_create(request):
    """Создание нового тура администратором через браузер."""
    if request.method == 'POST':
        form = TourForm(request.POST)
        if form.is_valid():
            tour = form.save()
            messages.success(request, f"Тур «{tour.title}» успешно создан!")
            return redirect('tours:tour_detail', pk=tour.pk)
    else:
        form = TourForm()
    return render(request, 'tours/tour_form.html', {'form': form, 'title': 'Новый тур'})


@staff_required
@transaction.atomic
def tour_update(request, pk):
    """Редактирование тура администратором."""
    tour = get_object_or_404(Tour, pk=pk)
    if request.method == 'POST':
        form = TourForm(request.POST, instance=tour)
        if form.is_valid():
            tour = form.save()
            messages.success(request, f"Тур «{tour.title}» успешно обновлен!")
            return redirect('tours:tour_detail', pk=tour.pk)
    else:
        form = TourForm(instance=tour)
    return render(request, 'tours/tour_form.html', {'form': form, 'title': 'Изменить тур', 'tour': tour})


@staff_required
def tour_delete(request, pk):
    """Удаление тура администратором."""
    tour = get_object_or_404(Tour, pk=pk)
    if request.method == 'POST':
        title = tour.title
        tour.delete()
        messages.warning(request, f"Тур «{title}» успешно удален.")
        return redirect('tours:tour_list')
    return render(request, 'tours/tour_confirm_delete.html', {'tour': tour})


# ==========================================
# Аутентификация
# ==========================================

def user_register(request):
    if request.user.is_authenticated:
        return redirect('tours:tour_list')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}! Регистрация прошла успешно.")
            return redirect('tours:tour_list')
    else:
        form = UserRegistrationForm()
    return render(request, 'tours/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('tours:tour_list')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"С возвращением, {user.username}!")
            target = request.GET.get('next')
            if target and target.startswith('/') and url_has_allowed_host_and_scheme(target, {request.get_host()}):
                return redirect(target)
            return redirect('tours:tour_list')
    else:
        form = AuthenticationForm()
    return render(request, 'tours/login.html', {
        'form': form,
        'show_demo': settings.DEBUG and settings.SHOW_DEMO_ACCOUNTS,
    })


@require_POST
def user_logout(request):
    logout(request)
    messages.info(request, "Вы успешно вышли из системы.")
    return redirect('tours:tour_list')
