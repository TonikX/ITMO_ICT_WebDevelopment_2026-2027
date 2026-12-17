from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
urlpatterns = [
    path('', views.owner_list, name='owner_list'),
    path('owners/', views.owner_list, name='owners'),
    path('owner/create/', views.owner_create, name='owner_create'),
    path('owner/<int:owner_id>/', views.owner_detail, name='owner_detail'),
    path('cars/', views.CarListView.as_view(), name='car_list'),
    path('car/create/', views.CarCreateView.as_view(), name='car_create'),
    path('car/<int:pk>/', views.CarDetailView.as_view(), name='car_detail'),
    path('car/<int:pk>/update/', views.CarUpdateView.as_view(), name='car_update'),
    path('car/<int:pk>/delete/', views.CarDeleteView.as_view(), name='car_delete'),
    path('login/', auth_views.LoginView.as_view(template_name='project_first_app/form.html', extra_context={'title': 'Вход'}), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
