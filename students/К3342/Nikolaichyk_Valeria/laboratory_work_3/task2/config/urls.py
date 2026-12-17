from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from zoo.views import AnimalViewSet, DepartmentViewSet, HabitatZoneViewSet, SpeciesViewSet,EmployeeViewSet,AnimalKeeperViewSet,AnimalEnclosureViewSet, BuildingViewSet,EnclosureViewSet, AnimalLeaseViewSet, ZooViewSet,BirdViewSet,ReptileViewSet, DietTypeViewSet, DietViewSet, AnimalDietViewSet,VeterinarianAssignmentViewSet, OrganizationViewSet,AnimalPurchaseViewSet

router = DefaultRouter()
router.register("species", SpeciesViewSet)
router.register("departments", DepartmentViewSet)
router.register("habitat-zones", HabitatZoneViewSet)
router.register("animals", AnimalViewSet)
router.register("employees", EmployeeViewSet)
router.register("animal-keepers", AnimalKeeperViewSet)
router.register("buildings", BuildingViewSet)
router.register("enclosures", EnclosureViewSet)
router.register("animal-enclosures", AnimalEnclosureViewSet)
router.register("zoos", ZooViewSet)
router.register("animal-leases", AnimalLeaseViewSet)
router.register("birds", BirdViewSet)
router.register("reptiles", ReptileViewSet)
router.register("diet-types", DietTypeViewSet)
router.register("diets", DietViewSet)
router.register("animal-diets", AnimalDietViewSet)
router.register("veterinarian-assignments", VeterinarianAssignmentViewSet)
router.register("organizations", OrganizationViewSet)
router.register("animal-purchases", AnimalPurchaseViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("api/reports/", include("zoo.reports")),
]