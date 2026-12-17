from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Case, Count, DateTimeField, F, Q, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import FlightFilterForm, ReviewForm, SeatForm, SignUpForm
from .models import SEAT_COUNT, Flight, Reservation


def flight_list(request):
    filters = FlightFilterForm(request.GET)
    flights = Flight.objects.annotate(
        event_at=Case(
            When(direction=Flight.Direction.ARRIVAL, then=F("arrival_at")),
            default=F("departure_at"),
            output_field=DateTimeField(),
        ),
        reserved_count=Count("reservations"),
    ).order_by("event_at", "number", "pk")
    filters.is_valid()
    query = filters.cleaned_data.get("q")
    direction = filters.cleaned_data.get("direction")
    date = filters.cleaned_data.get("date")
    if query:
        flights = flights.filter(
            Q(number__icontains=query) | Q(airline__icontains=query)
            | Q(origin__icontains=query) | Q(destination__icontains=query)
        )
    if direction:
        flights = flights.filter(direction=direction)
    if date:
        flights = flights.filter(event_at__date=date)
    page = Paginator(flights, 8).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "flights/board.html", {
        "filters": filters, "page": page, "params": params.urlencode(), "seat_count": SEAT_COUNT,
    })


def flight_detail(request, flight_id, review_form=None):
    flight = get_object_or_404(Flight, pk=flight_id)
    reservation = None
    if request.user.is_authenticated:
        reservation = flight.reservations.filter(passenger=request.user).first()
    return render(request, "flights/detail.html", {
        "flight": flight,
        "reservation": reservation,
        "available_count": SEAT_COUNT - flight.reservations.count(),
        "reviews": flight.reviews.select_related("author"),
        "review_form": review_form if review_form is not None else ReviewForm(),
    })


def signup(request):
    if request.user.is_authenticated:
        return redirect("flight_list")
    form = SignUpForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Учётная запись создана.")
        return redirect("flight_list")
    return render(request, "flights/signup.html", {"form": form})


@require_POST
def signout(request):
    logout(request)
    return redirect("flight_list")


@login_required
def my_reservations(request):
    entries = request.user.reservations.select_related("flight").order_by("flight__departure_at", "pk")
    return render(request, "flights/reservations.html", {"entries": entries})


def available_seats(flight, reservation):
    taken = flight.reservations.all()
    if reservation is not None:
        taken = taken.exclude(pk=reservation.pk)
    occupied = set(taken.values_list("seat", flat=True))
    return [seat for seat in range(1, SEAT_COUNT + 1) if seat not in occupied]


@login_required
def reservation_form(request, flight_id=None, reservation_id=None):
    reservation = None
    if reservation_id is not None:
        reservation = get_object_or_404(
            Reservation.objects.select_related("flight"), pk=reservation_id, passenger=request.user
        )
        flight = reservation.flight
    else:
        flight = get_object_or_404(Flight, pk=flight_id)
        if flight.reservations.filter(passenger=request.user).exists():
            messages.info(request, "У вас уже есть бронь на этот рейс.")
            return redirect("my_reservations")

    seats = available_seats(flight, reservation)
    form = SeatForm(
        request.POST if request.method == "POST" else None,
        available_seats=seats,
        initial={"seat": reservation.seat} if reservation else None,
    )
    if request.method == "POST" and form.is_valid():
        seat = form.cleaned_data["seat"]
        try:
            if reservation is None:
                with transaction.atomic():
                    Reservation.objects.create(flight=flight, passenger=request.user, seat=seat)
            else:
                with transaction.atomic():
                    current = get_object_or_404(
                        Reservation.objects.select_for_update(), pk=reservation.pk, passenger=request.user
                    )
                    current.seat = seat
                    current.save(update_fields=["seat"])
        except IntegrityError:
            form = SeatForm(request.POST, available_seats=available_seats(flight, reservation))
            form.add_error(None, "Место уже занято или у вас уже есть бронь на этот рейс.")
        else:
            messages.success(request, "Бронь обновлена." if reservation else "Место забронировано.")
            return redirect("my_reservations")
    return render(request, "flights/seat_form.html", {
        "flight": flight, "reservation": reservation, "form": form, "has_seats": bool(seats),
    })


@login_required
def reservation_delete(request, reservation_id):
    reservation = get_object_or_404(
        Reservation.objects.select_related("flight"), pk=reservation_id, passenger=request.user
    )
    if request.method == "POST":
        reservation.delete()
        messages.success(request, "Бронь удалена.")
        return redirect("my_reservations")
    return render(request, "flights/delete.html", {"reservation": reservation})


@login_required
@require_POST
def review_create(request, flight_id):
    flight = get_object_or_404(Flight, pk=flight_id)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.flight = flight
        review.author = request.user
        review.flight_date = timezone.localdate(flight.board_time)
        review.save()
        messages.success(request, "Отзыв добавлен.")
        return redirect("flight_detail", flight_id=flight.pk)
    return flight_detail(request, flight.pk, review_form=form)


@login_required
def passengers(request, flight_id):
    if not request.user.is_staff:
        raise PermissionDenied
    flight = get_object_or_404(Flight, pk=flight_id)
    entries = flight.reservations.select_related("passenger").order_by("seat")
    return render(request, "flights/passengers.html", {"flight": flight, "entries": entries})
