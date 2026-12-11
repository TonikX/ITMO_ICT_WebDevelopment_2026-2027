from django.urls import path
from . import views
from django.views.generic import RedirectView

urlpatterns = [
    path('', views.race_list, name='race_list'),
    path('register/', RedirectView.as_view(
        pattern_name='account_register',
        permanent=False
    ),
    name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('driver/create/', views.create_driver, name='create_driver'),
    path('driver/edit/', views.edit_driver, name='edit_driver'),
    path('race/<int:race_id>/', views.race_detail, name='race_detail'),
    path('race/<int:race_id>/manage/', views.manage_race, name='manage_race'),
    path('race/<int:race_id>/register/', views.register_for_race, name='register_for_race'),
    path('my-registrations/', views.my_registrations, name='my_registrations'),
    path('registration/<int:registration_id>/edit/', views.edit_registration, name='edit_registration'),
    path('registration/<int:registration_id>/delete/', views.delete_registration, name='delete_registration'),
]