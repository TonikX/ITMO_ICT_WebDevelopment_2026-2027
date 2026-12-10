import datetime
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.generic import DeleteView, ListView, UpdateView
from .forms import BookingForm, RegisterForm, ReviewForm
from .models import Booking, Review, Room


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно!")
            return redirect("room_list")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("/")


class RoomListView(ListView):
    model = Room
    template_name = "room_list.html"
    context_object_name = "rooms"
    paginate_by = 4

    def get_queryset(self):
        queryset = Room.objects.all()

        search_query = self.request.GET.get("search")
        if search_query:
            q1 = queryset.filter(hotel__name__icontains=search_query)
            q2 = queryset.filter(amenities__icontains=search_query)
            q3 = queryset.filter(room_number__icontains=search_query)
            queryset = q1 | q2 | q3

        room_type = self.request.GET.get("room_type")
        if room_type:
            queryset = queryset.filter(room_type=room_type)

        max_price = self.request.GET.get("max_price")
        if max_price:
            queryset = queryset.filter(price_per_night__lte=max_price)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["room_types"] = Room.ROOM_TYPES
        return context

def room_detail_view(request, pk):
    try:
        room = Room.objects.get(pk=pk)
    except Room.DoesNotExist:
        raise Http404("Room does not exist")

    reviews = room.reviews.all().order_by("-id")
    booking_form = BookingForm()

    if request.method == "POST" and "book_room" in request.POST:
        if not request.user.is_authenticated:
            return redirect("login")
        booking_form = BookingForm(request.POST)
        if booking_form.is_valid():
            booking = booking_form.save(commit=False)
            booking.user = request.user
            booking.room = room
            booking.save()
            messages.success(request, "Номер успешно забронирован!")
            return redirect("my_bookings")

    if request.method == "POST" and "send_review" in request.POST:
        if not request.user.is_authenticated:
            return redirect("login")

        existing_review = Review.objects.filter(
            author=request.user, room=room
        ).first()
        review_form = ReviewForm(request.POST, instance=existing_review)

        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.author = request.user
            review.room = room
            review.save()

            if existing_review:
                messages.success(request, "Ваш отзыв успешно обновлен!")
            else:
                messages.success(request, "Спасибо! Ваш отзыв опубликован!")
            return redirect("room_detail", pk=room.pk)

    return render(
        request,
        "room_detail.html",
        {"room": room, "reviews": reviews, "booking_form": booking_form})


class MyBookingsView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = "my_bookings.html"
    context_object_name = "bookings"
    paginate_by = 15

    def get_queryset(self):
        if self.request.user.is_staff:
            queryset = Booking.objects.all().order_by("-id")
            search_query = self.request.GET.get("search")
            if search_query:
                if search_query.isdigit():
                    queryset = queryset.filter(id=search_query)
                else:
                    q1 = queryset.filter(user__first_name__icontains=search_query)
                    q2 = queryset.filter(user__last_name__icontains=search_query)
                    q3 = queryset.filter(room__hotel__name__icontains=search_query)
                    queryset = q1 | q2 | q3
            return queryset

        return Booking.objects.filter(user=self.request.user).order_by("-id")


class BookingUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Booking
    form_class = BookingForm
    template_name = "booking_form.html"
    success_url = "/my-bookings/"

    def test_func(self):
        booking = self.get_object()
        return self.request.user == booking.user or self.request.user.is_staff


class BookingDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Booking
    template_name = "booking_confirm_delete.html"
    success_url = "/my-bookings/"

    def test_func(self):
        booking = self.get_object()
        return self.request.user == booking.user or self.request.user.is_staff


class GuestListView(ListView):
    model = Booking
    template_name = "guest_list.html"
    context_object_name = "recent_guests"
    paginate_by = 15

    def get_queryset(self):
        one_month_ago = datetime.datetime.now().date() - datetime.timedelta(days=30)
        return Booking.objects.filter(
            status__in=["CHECKED_IN", "CHECKED_OUT"],
            check_in_date__gte=one_month_ago,
        ).order_by("-check_in_date")


def change_booking_status(request, pk, status):
    if not request.user.is_staff:
        messages.error(request, "Недостаточно прав!")
        return redirect("my_bookings")

    try:
        booking = Booking.objects.get(pk=pk)
    except Booking.DoesNotExist:
        raise Http404("Booking does not exist")

    if status in dict(Booking.STATUS_CHOICES):
        booking.status = status
        booking.save()
        messages.success(request, f"Статус брони #{booking.id} обновлен!")

    return redirect("my_bookings")