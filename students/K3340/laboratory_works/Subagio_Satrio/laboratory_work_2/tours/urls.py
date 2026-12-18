"""Маршруты приложения tours."""

from django.urls import path

from . import views

urlpatterns = [
    # Список и детали
    path('', views.tour_list, name='tour_list'),
    path('tour/<int:pk>/', views.TourDetail.as_view(), name='tour_detail'),

    # Аутентификация
    path('register/', views.register, name='register'),

    # Бронирования
    path('tour/<int:pk>/reserve/', views.ReservationCreate.as_view(),
         name='reservation_create'),
    path('reservation/<int:pk>/edit/', views.ReservationUpdate.as_view(),
         name='reservation_update'),
    path('reservation/<int:pk>/delete/', views.ReservationDelete.as_view(),
         name='reservation_delete'),
    path('my/reservations/', views.my_reservations, name='my_reservations'),

    # Отзывы
    path('tour/<int:pk>/review/', views.ReviewCreate.as_view(),
         name='review_create'),

    # Отчёт для сотрудников
    path('sold/', views.sold_tours, name='sold_tours'),
]
