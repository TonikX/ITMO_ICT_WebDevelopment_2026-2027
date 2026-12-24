from datetime import date

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView
from django.http import HttpResponseForbidden
from .forms import RegisterForm, ReservationForm, FlightReviewForm
from .models import Flight, Reservation, FlightReview
def home(request):
    return render(request, 'home.html', using='jinja2')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(
        request,
        'register.html',
        {'form': form},
        using='jinja2'
    )


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm(request)

    return render(
        request,
        'login.html',
        {'form': form},
        using='jinja2'
    )


@require_POST
def logout_view(request):
    logout(request)
    return redirect('home')


class FlightListView(ListView):
    model = Flight
    template_name = 'flights/flight_list.html'
    template_engine = 'jinja2'
    context_object_name = 'flights'
    paginate_by = 10

    def get_queryset(self):
        queryset = Flight.objects.all()

        self.search_query = self.request.GET.get('q', '').strip()
        self.selected_type = self.request.GET.get('flight_type', '')
        self.selected_airline = self.request.GET.get('airline', '')
        self.selected_date = self.request.GET.get('date', '')

        # Поиск по номеру рейса и авиакомпании
        if self.search_query:
            queryset = queryset.filter(
                Q(flight_number__icontains=self.search_query) |
                Q(airline__icontains=self.search_query)
            )

        # Фильтр по типу рейса
        if self.selected_type in Flight.FlightType.values:
            queryset = queryset.filter(flight_type=self.selected_type)

        # Фильтр по авиакомпании
        if self.selected_airline:
            queryset = queryset.filter(airline=self.selected_airline)

        # Фильтр по дате вылета или прилёта
        if self.selected_date:
            try:
                selected_date = date.fromisoformat(self.selected_date)

                queryset = queryset.filter(
                    Q(departure__date=selected_date) |
                    Q(arrival__date=selected_date)
                )
            except ValueError:
                self.selected_date = ''

        return queryset.order_by('departure')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        page_obj = context['page_obj']
        paginator = context['paginator']

        # Формируем компактный диапазон страниц
        page_range = paginator.get_elided_page_range(
            number=page_obj.number,
            on_each_side=2,
            on_ends=1
        )

        context['page_range'] = [
            {
                'number': page,
                'current': page == page_obj.number,
                'ellipsis': False
            }
            if page != paginator.ELLIPSIS
            else {
                'number': None,
                'current': False,
                'ellipsis': True
            }
            for page in page_range
        ]

        # Сохраняем поисковые параметры при переключении страниц
        def page_url(number):
            params = self.request.GET.copy()
            params['page'] = number
            return '?' + params.urlencode()

        context['page_url'] = page_url
        context['search_query'] = self.search_query
        context['selected_type'] = self.selected_type
        context['selected_airline'] = self.selected_airline
        context['selected_date'] = self.selected_date

        context['flight_type_choices'] = Flight.FlightType.choices

        context['airlines'] = (
            Flight.objects.order_by('airline')
            .values_list('airline', flat=True)
            .distinct()
        )

        return context


class FlightDetailView(DetailView):
    model = Flight
    template_name = 'flights/flight_detail.html'
    template_engine = 'jinja2'
    context_object_name = 'flight'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        occupied_seats = Reservation.objects.filter(
            flight=self.object
        ).values_list('seat_number', flat=True)

        context['occupied_seats'] = list(occupied_seats)
        context['reviews'] = self.object.reviews.select_related('user').all()

        if self.request.user.is_authenticated:
            context['reservation_form'] = ReservationForm(
                flight=self.object
            )

        return context


@login_required(login_url='login')
@require_POST
def book_flight(request, pk):
    flight = get_object_or_404(Flight, pk=pk)
    form = ReservationForm(request.POST, flight=flight)

    if form.is_valid():
        try:
            with transaction.atomic():
                reservation = Reservation.objects.create(
                    user=request.user,
                    flight=flight,
                    seat_number=form.cleaned_data['seat_number']
                )

        except IntegrityError:
            messages.error(
                request,
                'Это место уже забронировал другой пользователь.'
            )
        else:
            messages.success(
                request,
                f'Место забронировано! Номер брони: {reservation.booking_code}'
            )

    else:
        messages.error(
            request,
            'Не удалось создать бронирование. ' + str(form.errors.as_text())
        )

    return redirect('flight_detail', pk=flight.pk)



@login_required(login_url='login')
def my_reservations(request):
    reservations = Reservation.objects.filter(
        user=request.user
    ).select_related('flight').order_by('-created_at')

    return render(
        request,
        'reservations/my_reservations.html',
        {'reservations': reservations},
        using='jinja2'
    )


@login_required(login_url='login')
def reservation_update(request, pk):
    reservation = get_object_or_404(
        Reservation,
        pk=pk,
        user=request.user
    )

    if reservation.ticket_number:
        messages.error(request, 'Билет уже оформлен. Изменение бронирования недоступно.')
        return redirect('my_reservations')

    if request.method == 'POST':
        form = ReservationForm(
            request.POST,
            flight=reservation.flight,
            reservation=reservation
        )

        if form.is_valid():
            try:
                with transaction.atomic():
                    reservation.seat_number = form.cleaned_data['seat_number']
                    reservation.save(update_fields=['seat_number'])

            except IntegrityError:
                messages.error(request, 'Это место уже занято.')
            else:
                messages.success(request, 'Бронирование успешно изменено.')
                return redirect('my_reservations')

    else:
        form = ReservationForm(
            flight=reservation.flight,
            reservation=reservation,
            initial={'seat_number': reservation.seat_number}
        )

    return render(
        request,
        'reservations/reservation_update.html',
        {
            'reservation': reservation,
            'form': form,
        },
        using='jinja2'
    )


@login_required(login_url='login')
def reservation_delete(request, pk):
    reservation = get_object_or_404(
        Reservation,
        pk=pk,
        user=request.user
    )

    if reservation.ticket_number:
        messages.error(request, 'Билет уже оформлен. Удаление бронирования недоступно.')
        return redirect('my_reservations')

    if request.method == 'POST':
        reservation.delete()
        messages.success(request, 'Бронирование удалено.')
        return redirect('my_reservations')

    return render(
        request,
        'reservations/reservation_confirm_delete.html',
        {'reservation': reservation},
        using='jinja2'
    )

@login_required(login_url='login')
def flight_passengers(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden(
            'У вас нет доступа к этой странице.'
        )

    flight = get_object_or_404(Flight, pk=pk)

    reservations = Reservation.objects.filter(
        flight=flight
    ).select_related('user').order_by('seat_number')

    return render(
        request,
        'flights/flight_passengers.html',
        {
            'flight': flight,
            'reservations': reservations,
        },
        using='jinja2'
    )


@login_required(login_url='login')
def review_create(request, pk):
    flight = get_object_or_404(Flight, pk=pk)

    if request.method == 'POST':
        form = FlightReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.flight = flight
            review.save()

            messages.success(request, 'Ваш отзыв успешно опубликован.')
            return redirect('flight_detail', pk=flight.pk)

    else:
        form = FlightReviewForm()

    return render(
        request,
        'flights/review_form.html',
        {
            'form': form,
            'flight': flight,
        },
        using='jinja2'
    )


@login_required(login_url='login')
def staff_dashboard(request):
    if not request.user.is_staff:
        return HttpResponseForbidden(
            'У вас нет доступа к панели администратора.'
        )

    flights = Flight.objects.all().order_by('departure')

    return render(
        request,
        'staff/dashboard.html',
        {'flights': flights},
        using='jinja2'
    )

