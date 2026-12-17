from django.urls import path
from . import views

app_name = 'tours'

urlpatterns = [
    # Главная и каталог туров
    path('', views.tour_list, name='tour_list'),
    path('tour/<int:pk>/', views.tour_detail, name='tour_detail'),
    path('tour/<int:pk>/reserve/', views.create_reservation, name='create_reservation'),
    path('tour/<int:pk>/review/', views.add_review, name='add_review'),

    # Личный кабинет и управление бронированиями
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('reservation/<int:pk>/edit/', views.update_reservation, name='update_reservation'),
    path('reservation/<int:pk>/delete/', views.delete_reservation, name='delete_reservation'),

    # Аналитический отчет: Проданные туры по странам
    path('sales-by-country/', views.sales_by_country, name='sales_by_country'),

    # Клиентские действия Администратора (is_staff)
    path('staff/reservations/', views.admin_reservations, name='admin_reservations'),
    path('staff/reservation/<int:pk>/approve/', views.admin_approve_reservation, name='admin_approve_reservation'),
    path('staff/reservation/<int:pk>/reject/', views.admin_reject_reservation, name='admin_reject_reservation'),
    path('staff/tour/new/', views.tour_create, name='tour_create'),
    path('staff/tour/<int:pk>/edit/', views.tour_update, name='tour_update'),
    path('staff/tour/<int:pk>/delete/', views.tour_delete, name='tour_delete'),

    # Авторизация
    path('register/', views.user_register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]
