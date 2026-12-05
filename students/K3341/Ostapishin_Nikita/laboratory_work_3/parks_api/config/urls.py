from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from parks import views

router = DefaultRouter()
router.register("companies", views.CompanyViewSet)
router.register("decorators", views.DecoratorViewSet)
router.register("sites", views.SiteViewSet)
router.register("zones", views.ZoneViewSet)
router.register("species", views.SpeciesViewSet)
router.register("plants", views.PlantViewSet)
router.register("employees", views.EmployeeViewSet)
router.register("care-assignments", views.CareAssignmentViewSet)
router.register("watering-rules", views.WateringRuleViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("api/", include(router.urls)),
    path("analytics/sites/", views.site_counts),
    path("analytics/employees/", views.employee_counts),
    path("analytics/coworkers/", views.coworkers),
    path("analytics/popular-species/", views.popular_species),
    path("analytics/employee-plants/", views.employee_plants),
    path("report/", views.plant_report),
]
