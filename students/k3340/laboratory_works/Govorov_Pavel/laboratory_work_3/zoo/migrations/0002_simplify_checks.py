from typing import ClassVar

from django.db import migrations

SQL = """
DROP TRIGGER IF EXISTS check_related_animal ON zoo.winter_trips;
DROP TRIGGER IF EXISTS check_related_animal ON zoo.hibernations;
DROP FUNCTION IF EXISTS zoo.animals_in_cages(date);

CREATE OR REPLACE FUNCTION zoo.check_animal(animal_no integer) RETURNS void
LANGUAGE plpgsql SET search_path = zoo, public AS $$
DECLARE
    pet animals%ROWTYPE;
BEGIN
    -- Serialize concurrent changes to the same animal and its assignments.
    UPDATE animals SET name = name WHERE id = animal_no RETURNING * INTO pet;
    IF NOT FOUND THEN
        RETURN;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM cage_stays WHERE animal_id = animal_no)
       OR NOT EXISTS (SELECT 1 FROM animal_diets WHERE animal_id = animal_no) THEN
        RAISE EXCEPTION 'Animal % needs a cage and a diet', animal_no USING ERRCODE = '23514';
    END IF;

    IF (SELECT count(*) FROM animal_staff WHERE animal_id = animal_no AND job = 'keeper') < 2 THEN
        RAISE EXCEPTION 'Animal % needs at least two keepers', animal_no USING ERRCODE = '23514';
    END IF;

    IF (pet.owned_since IS NULL OR pet.owned_since > pet.arrival_date)
       AND NOT EXISTS (
           SELECT 1 FROM rentals
           WHERE animal_id = animal_no AND direction = 'incoming'
             AND start_date <= pet.arrival_date AND end_date > pet.arrival_date
       ) THEN
        RAISE EXCEPTION 'Animal % must be owned or rented on arrival', animal_no
            USING ERRCODE = '23514';
    END IF;

    IF EXISTS (
        SELECT 1 FROM rentals WHERE animal_id = animal_no AND (
            start_date < pet.birth_date
            OR (direction = 'incoming' AND end_date > pet.owned_since)
            OR (direction = 'outgoing' AND (pet.owned_since IS NULL OR start_date < pet.owned_since))
        )
    ) THEN
        RAISE EXCEPTION 'Rental dates conflict with birth or ownership of animal %', animal_no
            USING ERRCODE = '23514';
    END IF;
END;
$$;

CREATE OR REPLACE FUNCTION zoo.check_pet_row() RETURNS trigger
LANGUAGE plpgsql SET search_path = zoo, public AS $$
BEGIN
    PERFORM check_animal(NEW.id);
    RETURN NULL;
END;
$$;

CREATE OR REPLACE FUNCTION zoo.check_pet_link() RETURNS trigger
LANGUAGE plpgsql SET search_path = zoo, public AS $$
BEGIN
    IF TG_OP <> 'DELETE' THEN
        PERFORM check_animal(NEW.animal_id);
    END IF;
    IF TG_OP = 'DELETE' OR (TG_OP = 'UPDATE' AND OLD.animal_id <> NEW.animal_id) THEN
        PERFORM check_animal(OLD.animal_id);
    END IF;
    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS check_new_animal ON zoo.animals;
CREATE CONSTRAINT TRIGGER check_new_animal
AFTER INSERT ON zoo.animals DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION zoo.check_pet_row();

DROP TRIGGER IF EXISTS check_changed_animal ON zoo.animals;
CREATE CONSTRAINT TRIGGER check_changed_animal
AFTER UPDATE ON zoo.animals DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW WHEN (OLD IS DISTINCT FROM NEW)
EXECUTE FUNCTION zoo.check_pet_row();

DO $$
DECLARE
    table_name text;
BEGIN
    FOREACH table_name IN ARRAY ARRAY['rentals', 'cage_stays', 'animal_diets', 'animal_staff'] LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS check_related_animal ON zoo.%I', table_name);
        EXECUTE format(
            'CREATE CONSTRAINT TRIGGER check_related_animal
             AFTER INSERT OR UPDATE OR DELETE ON zoo.%I DEFERRABLE INITIALLY DEFERRED
             FOR EACH ROW EXECUTE FUNCTION zoo.check_pet_link()', table_name
        );
    END LOOP;
END;
$$;
"""

REVERSE_SQL = """
DROP TRIGGER check_new_animal ON zoo.animals;
DROP TRIGGER check_changed_animal ON zoo.animals;
DROP TRIGGER check_related_animal ON zoo.rentals;
DROP TRIGGER check_related_animal ON zoo.cage_stays;
DROP TRIGGER check_related_animal ON zoo.animal_diets;
DROP TRIGGER check_related_animal ON zoo.animal_staff;
DROP FUNCTION zoo.check_pet_link();
DROP FUNCTION zoo.check_pet_row();
DROP FUNCTION zoo.check_animal(integer);
"""


class Migration(migrations.Migration):
    dependencies: ClassVar = [("zoo", "0001_initial")]
    operations: ClassVar = [migrations.RunSQL(SQL, REVERSE_SQL)]
