from django.contrib.auth.views import LoginView
from django.urls import path

from . import views

app_name = "practice"
urlpatterns = [
    path("login/", LoginView.as_view(
        template_name="practice/login.html", template_engine="jinja2", redirect_authenticated_user=True
    ), name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("owners/", views.owners, name="owners"),
    path("owners/create/", views.create_owner, name="owner_create"),
    path("owners/<int:pk>/", views.owner_detail, name="owner_detail"),
    path("cars/", views.CarList.as_view(), name="cars"),
    path("cars/create/", views.CarCreate.as_view(), name="car_create"),
    path("cars/<int:pk>/", views.CarDetail.as_view(), name="car_detail"),
    path("cars/<int:pk>/edit/", views.CarUpdate.as_view(), name="car_update"),
    path("cars/<int:pk>/delete/", views.CarDelete.as_view(), name="car_delete"),
]
