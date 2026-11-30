from rest_framework.routers import DefaultRouter

from .views import (
    AnimalSpeciesViewSet,
    HabitatZoneViewSet,
    AnimalViewSet,
    DietTypeViewSet,
    DietViewSet,
    AnimalDietViewSet,
    DepartmentViewSet,
    BuildingViewSet,
    EnclosureViewSet,
    FeatureViewSet,
    EnclosureFeatureViewSet,
    AnimalPlacementViewSet,
    EmployeeViewSet,
    KeeperViewSet,
    VeterinarianViewSet,
    AnimalKeeperViewSet,
    AnimalVeterinarianViewSet,
    BirdWinteringViewSet,
    AnimalHibernationViewSet,
    OrganizationViewSet,
    AnimalPurchaseViewSet,
    AnimalRentalViewSet,
)

router = DefaultRouter()

router.register(r'species', AnimalSpeciesViewSet, basename='species')
router.register(r'habitat-zones', HabitatZoneViewSet, basename='habitat-zone')
router.register(r'animals', AnimalViewSet, basename='animal')

router.register(r'diet-types', DietTypeViewSet, basename='diet-type')
router.register(r'diets', DietViewSet, basename='diet')
router.register(r'animal-diets', AnimalDietViewSet, basename='animal-diet')

router.register(r'departments', DepartmentViewSet, basename='department')
router.register(r'buildings', BuildingViewSet, basename='building')
router.register(r'enclosures', EnclosureViewSet, basename='enclosure')

router.register(r'features', FeatureViewSet, basename='feature')
router.register(
    r'enclosure-features',
    EnclosureFeatureViewSet,
    basename='enclosure-feature'
)

router.register(
    r'animal-placements',
    AnimalPlacementViewSet,
    basename='animal-placement'
)

router.register(r'employees', EmployeeViewSet, basename='employee')
router.register(r'keepers', KeeperViewSet, basename='keeper')
router.register(
    r'veterinarians',
    VeterinarianViewSet,
    basename='veterinarian'
)

router.register(
    r'animal-keepers',
    AnimalKeeperViewSet,
    basename='animal-keeper'
)

router.register(
    r'animal-veterinarians',
    AnimalVeterinarianViewSet,
    basename='animal-veterinarian'
)

router.register(
    r'bird-wintering',
    BirdWinteringViewSet,
    basename='bird-wintering'
)

router.register(
    r'animal-hibernation',
    AnimalHibernationViewSet,
    basename='animal-hibernation'
)

router.register(
    r'organizations',
    OrganizationViewSet,
    basename='organization'
)

router.register(
    r'animal-purchases',
    AnimalPurchaseViewSet,
    basename='animal-purchase'
)

router.register(
    r'animal-rentals',
    AnimalRentalViewSet,
    basename='animal-rental'
)

urlpatterns = router.urls