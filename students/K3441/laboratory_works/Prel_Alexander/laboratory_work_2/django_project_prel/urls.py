from django.contrib import admin
from django.contrib.auth.views import LoginView
from django.urls import include, path
from project_first_app import views
from hotels import views as hotel_views

urlpatterns = [
    path("", hotel_views.room_list, name="home"),
    path("hotels/", include("hotels.urls")),
    path("admin/", admin.site.urls),
    path("accounts/login/", LoginView.as_view(template_name="login.jinja"), name="login"),
    path("accounts/register/", views.register, name="register"),
    path("accounts/logout/", views.logout_user, name="logout"),
    path("practice/", include("project_first_app.urls")),
    path("owner/<int:owner_id>/", views.owner_detail),
]
