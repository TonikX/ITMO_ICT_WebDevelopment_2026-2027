from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('flights/', views.FlightListView.as_view(), name='flight_list'),
    path('flights/<int:pk>/', views.FlightDetailView.as_view(), name='flight_detail'),
    path('flights/<int:pk>/book/', views.book_flight, name='book_flight'),
    path('my-reservations/', views.my_reservations, name='my_reservations'),
    path('reservations/<int:pk>/update/', views.reservation_update, name='reservation_update'),
    path('reservations/<int:pk>/delete/', views.reservation_delete, name='reservation_delete'),
    path('flights/<int:pk>/passengers/', views.flight_passengers, name='flight_passengers'),
    path('flights/<int:pk>/reviews/create/', views.review_create, name='review_create'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
]
