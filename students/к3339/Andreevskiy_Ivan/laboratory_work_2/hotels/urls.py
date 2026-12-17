from django.urls import path
from . import views

urlpatterns = [
    # Главная страница
    path('', views.hotel_list, name='hotel_list'),

    # Авторизация
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Бронирования
    path('book/<int:room_id>/', views.BookRoomView.as_view(), name='book_room'),
    path('my-bookings/', views.MyBookingsView.as_view(), name='my_bookings'),
    path(
        'edit-booking/<int:booking_id>/',
        views.EditBookingView.as_view(),
        name='edit_booking'
    ),
    path(
        'cancel-booking/<int:booking_id>/',
        views.CancelBookingView.as_view(),
        name='cancel_booking'
    ),

    # Отзывы
    path('review/<int:room_id>/', views.add_review, name='add_review'),

    path('staff/bookings/', views.staff_bookings, name='staff_bookings'),
    path('staff/bookings/<int:booking_id>/stay/', views.change_stay, name='change_stay'),

    # Отчёт для сотрудников
    path('guest-report/', views.guest_report, name='guest_report'),
]