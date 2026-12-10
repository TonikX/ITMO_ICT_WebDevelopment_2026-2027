from django.urls import include, path

urlpatterns = [path("api/airport/", include("airport.urls"))]
