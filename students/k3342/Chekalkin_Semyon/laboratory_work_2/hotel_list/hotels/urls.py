from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import LoginForm
from .views import (
    GuestListView, HomeView, HotelDetailView, HotelListView, MyReservationsView, ReservationCancelView,
    ReservationCreateView, ReservationStatusView, ReservationUpdateView, ReviewCreateView,
    ReviewDeleteView, SignUpView, StaffReservationListView,
)

app_name = 'hotels'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('hotels/', HotelListView.as_view(), name='hotel_list'),
    path('hotels/<int:pk>/', HotelDetailView.as_view(), name='hotel_detail'),

    # Вход и выход: готовые view Django, задаём только шаблон и форму
    path('login/', LoginView.as_view(
        template_name='hotels/login.html',
        authentication_form=LoginForm,
        redirect_authenticated_user=True,   # уже вошедшего сразу отправить дальше
    ), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),   # работает только через POST
    path('signup/', SignUpView.as_view(), name='signup'),

    # Бронирование
    path('room-types/<int:room_type_pk>/book/', ReservationCreateView.as_view(),
         name='reservation_create'),
    path('my-reservations/', MyReservationsView.as_view(), name='my_reservations'),
    path('reservations/<int:pk>/edit/', ReservationUpdateView.as_view(),
         name='reservation_update'),
    path('reservations/<int:pk>/cancel/', ReservationCancelView.as_view(),
         name='reservation_cancel'),

    # Постояльцы за последний месяц (только для администраторов)
    path('guests/', GuestListView.as_view(), name='guests'),

    # Отзывы
    path('reservations/<int:pk>/review/', ReviewCreateView.as_view(),
         name='review_create'),

    # Только для администраторов: управление бронями и модерация отзывов
    path('staff/reservations/', StaffReservationListView.as_view(),
         name='staff_reservations'),
    # <str:action>: check_in / check_out / cancel
    path('staff/reservations/<int:pk>/<str:action>/', ReservationStatusView.as_view(),
         name='reservation_status'),
    path('staff/reviews/<int:pk>/delete/', ReviewDeleteView.as_view(),
         name='review_delete'),
]
