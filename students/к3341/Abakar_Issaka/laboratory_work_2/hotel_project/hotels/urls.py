from django.contrib.auth import views as auth_views
from django.urls import path

from . import views, views_reservations

urlpatterns = [
    path('', views.hotel_list, name='hotel_list'),
    path('hotels/<int:pk>/', views.hotel_detail, name='hotel_detail'),
    path('rooms/', views.room_list, name='room_list'),
    path('rooms/<int:pk>/', views.room_detail, name='room_detail'),

    path('my/reservations/', views_reservations.my_reservations, name='my_reservations'),
    path('reservations/<int:pk>/edit/', views_reservations.reservation_edit, name='reservation_edit'),
    path('reservations/<int:pk>/delete/', views_reservations.reservation_delete, name='reservation_delete'),
    path('guests/', views_reservations.guests_table, name='guests_table'),
    path('staff/reservations/', views_reservations.staff_reservations, name='staff_reservations'),

    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='hotels/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]