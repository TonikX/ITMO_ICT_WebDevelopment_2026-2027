from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.conference_list, name='conference_list'),
    path('conference/<int:pk>/', views.conference_detail, name='conference_detail'),
    path('conference/create/', views.conference_create, name='conference_create'),
    path('conference/<int:pk>/edit/', views.conference_update, name='conference_update'),
    path('conference/<int:pk>/delete/', views.conference_delete, name='conference_delete'),
    path('conference/<int:conference_id>/register/', views.registration_create, name='registration_create'),
    path('my-registrations/', views.my_registrations, name='my_registrations'),
    path('registration/<int:pk>/edit/', views.registration_update, name='registration_update'),
    path('registration/<int:pk>/delete/', views.registration_delete, name='registration_delete'),
    path('registration/<int:pk>/status/', views.registration_set_status, name='registration_set_status'),
    path('participants/', views.participants_table, name='participants_table'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='conferences/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]