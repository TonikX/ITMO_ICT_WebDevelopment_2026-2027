from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView

from .forms import LoginForm
from .views import (
    HotelDetailView, HotelListView, MyReservationsView, ReservationCancelView,
    ReservationCreateView, ReservationUpdateView, SignUpView,
)

app_name = 'hotels'

urlpatterns = [
    path('', TemplateView.as_view(template_name='hotels/home.html'), name='home'),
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
]
