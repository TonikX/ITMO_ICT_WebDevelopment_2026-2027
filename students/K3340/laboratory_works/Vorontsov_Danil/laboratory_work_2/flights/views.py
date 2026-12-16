from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import BookingForm, ReviewForm, TicketForm
from .models import Booking, Flight, Review


def flight_list(request):
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    flights = Flight.objects.annotate(booked=Count("bookings")).order_by("departure", "pk")
    if query:
        flights = flights.filter(
            Q(number__icontains=query) | Q(airline__icontains=query)
            | Q(origin__icontains=query) | Q(destination__icontains=query)
        )
    if kind in Flight.Kind.values:
        flights = flights.filter(kind=kind)

    page = Paginator(flights, 6).get_page(request.GET.get("page"))
    filters = request.GET.copy()
    filters.pop("page", None)
    return render(request, "flight_list.jinja", {
        "page": page, "query": query, "kind": kind, "query_string": filters.urlencode(),
    })


def flight_detail(request, pk):
    flight = get_object_or_404(Flight, pk=pk)
    passengers = list(flight.bookings.select_related("passenger"))
    return render(request, "flight_detail.jinja", {
        "flight": flight,
        "passengers": passengers,
        "free_seats": flight.capacity - len(passengers),
        "own_booking": flight.bookings.filter(passenger_id=request.user.pk).first(),
        "reviews": flight.reviews.select_related("author"),
    })


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("flight_list")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        login(request, form.save())
        return redirect("flight_list")
    return render(request, "form.jinja", {"form": form, "title": "Регистрация", "button": "Зарегистрироваться"})


@require_POST
def signout(request):
    logout(request)
    return redirect("flight_list")


@login_required
def my_bookings(request):
    bookings = request.user.bookings.select_related("flight").order_by("flight__departure")
    return render(request, "bookings.jinja", {"bookings": bookings})


@login_required
@require_http_methods(["GET", "POST"])
def booking_form(request, pk, create=False):
    if create:
        flight = get_object_or_404(Flight, pk=pk)
        existing = flight.bookings.filter(passenger=request.user).first()
        if existing:
            return redirect("booking_edit", pk=existing.pk)
        booking = Booking(flight=flight, passenger=request.user)
        title = "Забронировать место"
    else:
        booking = get_object_or_404(request.user.bookings.select_related("flight"), pk=pk)
        title = "Изменить место"

    form = BookingForm(request.POST if request.method == "POST" else None, instance=booking)

    if form.is_valid():
        try:
            with transaction.atomic():
                booking.seat = form.cleaned_data["seat"]
                booking.save(update_fields=None if create else ["seat"])
        except IntegrityError:
            form.add_error("seat", "Место уже занято или у вас уже есть бронирование на этот рейс.")
        else:
            return redirect("flight_detail", pk=booking.flight_id)
    return render(request, "form.jinja", {"form": form, "title": title, "flight": booking.flight})


@login_required
@require_http_methods(["GET", "POST"])
def booking_delete(request, pk):
    booking = get_object_or_404(request.user.bookings.select_related("flight"), pk=pk)
    if request.method == "POST":
        booking.delete()
        return redirect("my_bookings")
    return render(request, "form.jinja", {
        "title": "Отменить бронирование",
        "flight": booking.flight,
        "description": f"Освободить место № {booking.seat}?",
        "button": "Подтвердить отмену",
    })


@login_required
@require_http_methods(["GET", "POST"])
def add_review(request, pk):
    flight = get_object_or_404(Flight, pk=pk)
    form = ReviewForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        Review.objects.create(flight=flight, author=request.user, **form.cleaned_data)
        return redirect("flight_detail", pk=pk)
    return render(request, "form.jinja", {"form": form, "title": "Отзыв о рейсе", "flight": flight})


@login_required
@require_http_methods(["GET", "POST"])
def issue_ticket(request, pk):
    if not request.user.is_staff:
        raise PermissionDenied
    booking = get_object_or_404(Booking.objects.select_related("flight", "passenger"), pk=pk)
    form = TicketForm(request.POST if request.method == "POST" else None, instance=booking)
    if form.is_valid():
        try:
            with transaction.atomic():
                booking.ticket_number = form.cleaned_data["ticket_number"]
                booking.save(update_fields=["ticket_number"])
        except IntegrityError:
            form.add_error("ticket_number", "Такой номер билета уже используется.")
        else:
            return redirect("flight_detail", pk=booking.flight_id)
    return render(request, "form.jinja", {
        "form": form, "title": "Оформление билета", "flight": booking.flight,
        "description": f"Пассажир {booking.passenger.username}, место № {booking.seat}",
    })
