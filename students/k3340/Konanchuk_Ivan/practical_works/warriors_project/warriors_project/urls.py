from django.urls import include, path

urlpatterns = [path("war/", include("warriors_app.urls"))]
