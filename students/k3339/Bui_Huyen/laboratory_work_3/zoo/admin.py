
from django.contrib import admin

from .models import (
    AnimalSpecies,
    HabitatZone,
    Animal,
    DietType,
    Diet,
    AnimalDiet,
    Department,
    Building,
    Enclosure,
    Feature,
    EnclosureFeature,
    AnimalPlacement,
    Employee,
    Keeper,
    Veterinarian,
    AnimalKeeper,
    AnimalVeterinarian,
    BirdWintering,
    AnimalHibernation,
    Organization,
    AnimalPurchase,
    AnimalRental,
    ZooSystemSettings
)


# ============================================================
# Animal Management

@admin.register(AnimalSpecies)
class AnimalSpeciesAdmin(admin.ModelAdmin):
    list_display = ('id_species', 'name_species', 'animal_class')
    list_filter = ('animal_class',)
    search_fields = ('name_species',)


@admin.register(HabitatZone)
class HabitatZoneAdmin(admin.ModelAdmin):
    list_display = (
        'id_habitat_zone',
        'name_habitat_zone',
        'continent',
        'country_habitat',
    )
    list_filter = ('continent', 'country_habitat')
    search_fields = ('name_habitat_zone',)


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = (
        'id_animal',
        'name',
        'species',
        'gender',
        'birth_date',
        'habitat_zone',
    )
    list_filter = ('gender', 'species', 'habitat_zone')
    search_fields = ('name',)


# ============================================================
# Diet Management

@admin.register(DietType)
class DietTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_diet_type')
    search_fields = ('name_diet_type',)


@admin.register(Diet)
class DietAdmin(admin.ModelAdmin):
    list_display = ('id_diet', 'num_diet', 'name_diet', 'diet_type')
    list_filter = ('diet_type',)
    search_fields = ('name_diet',)


@admin.register(AnimalDiet)
class AnimalDietAdmin(admin.ModelAdmin):
    list_display = ('animal', 'diet', 'start_diet', 'end_diet')
    list_filter = ('diet',)
    search_fields = ('animal__name',)


# ============================================================
# Infrastructure Management

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id_dept', 'name_dept')
    search_fields = ('name_dept',)


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('id_building', 'name_building', 'building_type', 'department')
    list_filter = ('building_type', 'department')
    search_fields = ('name_building',)


@admin.register(Enclosure)
class EnclosureAdmin(admin.ModelAdmin):
    list_display = (
        'id_enclosure',
        'num_enclosure',
        'building',
        'type_enclosure',
        'is_isolated',
    )
    list_filter = ('type_enclosure', 'is_isolated', 'building')
    search_fields = ('num_enclosure',)


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ('id_feature', 'name_feature')
    search_fields = ('name_feature',)


@admin.register(EnclosureFeature)
class EnclosureFeatureAdmin(admin.ModelAdmin):
    list_display = ('enclosure', 'feature')
    list_filter = ('feature',)


@admin.register(AnimalPlacement)
class AnimalPlacementAdmin(admin.ModelAdmin):
    list_display = ('animal', 'enclosure', 'start_placement', 'end_placement')
    list_filter = ('enclosure',)
    search_fields = ('animal__name',)


# ============================================================
# Employee Management

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        'id_employee',
        'num_employee',
        'full_name',
        'phone',
        'email',
    )
    search_fields = ('num_employee', 'full_name', 'email')


@admin.register(Keeper)
class KeeperAdmin(admin.ModelAdmin):
    list_display = ('employee',)
    search_fields = ('employee__full_name',)


@admin.register(Veterinarian)
class VeterinarianAdmin(admin.ModelAdmin):
    list_display = ('employee',)
    search_fields = ('employee__full_name',)


@admin.register(AnimalKeeper)
class AnimalKeeperAdmin(admin.ModelAdmin):
    list_display = ('animal', 'keeper', 'keeper_start', 'keeper_end')
    list_filter = ('keeper',)
    search_fields = ('animal__name', 'keeper__employee__full_name')


@admin.register(AnimalVeterinarian)
class AnimalVeterinarianAdmin(admin.ModelAdmin):
    list_display = ('animal', 'veterinarian', 'vet_start', 'vet_end')
    list_filter = ('veterinarian',)
    search_fields = ('animal__name', 'veterinarian__employee__full_name')


# ============================================================
# Animal Special Records

@admin.register(BirdWintering)
class BirdWinteringAdmin(admin.ModelAdmin):
    list_display = (
        'id_wintering',
        'animal',
        'country_wintering',
        'departure_date',
        'arrival_date',
    )
    search_fields = ('animal__name', 'country_wintering')


@admin.register(AnimalHibernation)
class AnimalHibernationAdmin(admin.ModelAdmin):
    list_display = ('id_hibernation', 'animal', 'start_hibernation', 'end_hibernation')
    search_fields = ('animal__name',)


# ============================================================
# Organization Management

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('id_org', 'name_org', 'phone_org', 'email_org')
    search_fields = ('name_org', 'phone_org')


@admin.register(AnimalPurchase)
class AnimalPurchaseAdmin(admin.ModelAdmin):
    list_display = ('animal', 'seller', 'cost_purchase', 'purchase_date')
    list_filter = ('seller',)


@admin.register(AnimalRental)
class AnimalRentalAdmin(admin.ModelAdmin):
    list_display = (
        'id_rental',
        'animal',
        'direction',
        'partner',
        'start_rental',
        'end_rental',
        'cost_rental',
    )
    list_filter = ('direction', 'partner')
    search_fields = ('animal__name', 'partner__name_org')


@admin.register(ZooSystemSettings)
class ZooSystemSettingsAdmin(admin.ModelAdmin):
    list_display = ('zoo_name', 'timezone', 'currency', 'updated_at')
    readonly_fields = ('updated_at',)

    def has_add_permission(self, request):
        return not ZooSystemSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
