from django.urls import path

from . import views

urlpatterns = [
    path('', views.HotelListView.as_view(), name='hotel_list'),
    path('hotel/<int:pk>/', views.hotel_detail, name='hotel_detail'),
    path('room/<int:pk>/', views.room_detail, name='room_detail'),
    path('room/<int:pk>/reserve/', views.reserve_room, name='reserve_room'),
    path('room/<int:pk>/review/', views.add_review, name='add_review'),
    path('review/<int:pk>/delete/', views.delete_review, name='delete_review'),

    path('my/reservations/', views.MyReservationsView.as_view(), name='my_reservations'),
    path('reservation/<int:pk>/edit/', views.ReservationUpdateView.as_view(), name='reservation_edit'),
    path('reservation/<int:pk>/delete/', views.ReservationDeleteView.as_view(), name='reservation_delete'),

    path('guests/', views.guests_last_month, name='guests'),
    path('manage/reservations/', views.all_reservations, name='all_reservations'),
    path('manage/reservation/<int:pk>/<str:action>/', views.change_status, name='change_status'),

    path('register/', views.RegisterView.as_view(), name='register'),
]
