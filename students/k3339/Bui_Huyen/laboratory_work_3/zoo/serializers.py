from rest_framework import serializers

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
)


# ============================================================
# Animal Species

class AnimalSpeciesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalSpecies
        fields = [
            'id_species',
            'name_species',
            'animal_class',
            'descr_species',
            'normal_temp',
        ]


class AnimalShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = [
            'id_animal',
            'name',
            'birth_date',
            'gender',
        ]


class AnimalSpeciesDetailSerializer(serializers.ModelSerializer):
    animals = AnimalShortSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = AnimalSpecies
        fields = [
            'id_species',
            'name_species',
            'animal_class',
            'descr_species',
            'normal_temp',
            'animals',
        ]


# ============================================================
# Habitat

class HabitatZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitatZone
        fields = [
            'id_habitat_zone',
            'name_habitat_zone',
            'continent',
            'country_habitat',
            'description_habitat_zone',
        ]


# Animal
# ============================================================

class AnimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = [
            'id_animal',
            'name',
            'birth_date',
            'gender',
            'care_notes',
            'habitat_zone',
            'species',
        ]


# ============================================================
# Diet

class DietTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DietType
        fields = [
            'id',
            'name_diet_type',
            'descr_diet_type',
        ]


class DietSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diet
        fields = [
            'id_diet',
            'num_diet',
            'name_diet',
            'diet_type',
            'descr_diet',
        ]


class AnimalDietSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalDiet
        fields = [
            'animal',
            'start_diet',
            'diet',
            'end_diet',
        ]

    def validate(self, attrs):
        start = attrs.get('start_diet')
        end = attrs.get('end_diet')

        if start and end and end < start:
            raise serializers.ValidationError(
                'end_diet must be greater than or equal to start_diet.'
            )

        return attrs


class AnimalDietNestedSerializer(serializers.ModelSerializer):
    animal = AnimalShortSerializer(read_only=True)

    class Meta:
        model = AnimalDiet
        fields = [
            'animal',
            'start_diet',
            'end_diet',
        ]


class DietDetailSerializer(serializers.ModelSerializer):
    animal_diets = AnimalDietNestedSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Diet
        fields = [
            'id_diet',
            'num_diet',
            'name_diet',
            'diet_type',
            'descr_diet',
            'animal_diets',
        ]

# ============================================================
# Department / Building / Enclosure

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = [
            'id_dept',
            'name_dept',
            'descr_dept',
        ]


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = [
            'id_building',
            'name_building',
            'building_type',
            'department',
        ]


class EnclosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enclosure
        fields = [
            'id_enclosure',
            'num_enclosure',
            'building',
            'type_enclosure',
            'is_isolated',
        ]


# ============================================================
# Features

class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = [
            'id_feature',
            'name_feature',
        ]


class EnclosureFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnclosureFeature
        fields = [
            'enclosure',
            'feature',
        ]


# ============================================================
# Animal Placement

class AnimalPlacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalPlacement
        fields = [
            'animal',
            'enclosure',
            'start_placement',
            'end_placement',
        ]

    def validate(self, attrs):
        start = attrs.get('start_placement')
        end = attrs.get('end_placement')

        if start and end and end < start:
            raise serializers.ValidationError(
                'end_placement must be greater than or equal to start_placement.'
            )

        return attrs


# ============================================================
# Employees

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = [
            'id_employee',
            'num_employee',
            'full_name',
            'birth_date_emp',
            'phone',
            'email',
        ]


class KeeperSerializer(serializers.ModelSerializer):
    class Meta:
        model = Keeper
        fields = [
            'employee',
        ]


class VeterinarianSerializer(serializers.ModelSerializer):
    class Meta:
        model = Veterinarian
        fields = [
            'employee',
        ]


# ============================================================
# Animal - Keeper / Veterinarian

class AnimalKeeperSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalKeeper
        fields = [
            'animal',
            'keeper',
            'keeper_start',
            'keeper_end',
        ]

    def validate(self, attrs):
        start = attrs.get('keeper_start')
        end = attrs.get('keeper_end')

        if start and end and end < start:
            raise serializers.ValidationError(
                'keeper_end must be greater than or equal to keeper_start.'
            )

        return attrs


class AnimalVeterinarianSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalVeterinarian
        fields = [
            'animal',
            'veterinarian',
            'vet_start',
            'vet_end',
        ]

    def validate(self, attrs):
        start = attrs.get('vet_start')
        end = attrs.get('vet_end')

        if start and end and end < start:
            raise serializers.ValidationError(
                'vet_end must be greater than or equal to vet_start.'
            )

        return attrs


# ============================================================
# Bird Wintering

class BirdWinteringSerializer(serializers.ModelSerializer):
    class Meta:
        model = BirdWintering
        fields = [
            'id_wintering',
            'animal',
            'code',
            'country_wintering',
            'departure_date',
            'arrival_date',
        ]
        read_only_fields = [
            'id_wintering',
        ]

    def validate_animal(self, animal):
        if animal.species.animal_class != AnimalSpecies.AnimalClass.BIRD:
            raise serializers.ValidationError(
                'Only animals of the BIRD class can have wintering records.'
            )

        return animal

    def validate(self, attrs):
        departure = attrs.get('departure_date')
        arrival = attrs.get('arrival_date')

        if departure and arrival and arrival < departure:
            raise serializers.ValidationError(
                'arrival_date must be greater than or equal to departure_date.'
            )

        return attrs


# ============================================================
# Animal Hibernation

class AnimalHibernationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalHibernation
        fields = [
            'id_hibernation',
            'animal',
            'start_hibernation',
            'end_hibernation',
        ]
        read_only_fields = [
            'id_hibernation',
        ]

    def validate(self, attrs):
        animal = attrs.get('animal')
        start = attrs.get('start_hibernation')
        end = attrs.get('end_hibernation')

        # Проверка вида животного
        if animal and animal.species.animal_class == AnimalSpecies.AnimalClass.BIRD:
            raise serializers.ValidationError(
                'Birds cannot have hibernation records.'
            )
        
        # Проверка периода спячки
        if start and end and end < start:
            raise serializers.ValidationError(
                'end_hibernation must be greater than or equal to start_hibernation.'
            )

        return attrs


# ============================================================
# Organization

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = [
            'id_org',
            'name_org',
            'address',
            'phone_org',
            'email_org',
        ]


# ============================================================
# Animal Purchase

class AnimalPurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalPurchase
        fields = [
            'animal',
            'seller',
            'cost_purchase',
            'purchase_date',
        ]


# ============================================================
# Animal Rental

class AnimalRentalSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalRental
        fields = [
            'id_rental',
            'animal',
            'direction',
            'partner',
            'start_rental',
            'end_rental',
            'cost_rental',
        ]
        read_only_fields = [
            'id_rental',
        ]

    def validate(self, attrs):
        start = attrs.get('start_rental')
        end = attrs.get('end_rental')

        if start and end and end < start:
            raise serializers.ValidationError(
                'end_rental must be greater than or equal to start_rental.'
            )

        return attrs