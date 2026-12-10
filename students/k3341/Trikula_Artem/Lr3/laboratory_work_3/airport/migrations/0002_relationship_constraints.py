"""Ограничения согласованности связей между объектами аэропорта"""

from django.db import migrations


class Migration(migrations.Migration):
    """Добавляет ограничения базы данных для связанных ресурсов аэропорта"""

    dependencies = [("airport", "0001_initial")]
    operations = [
        migrations.RunSQL(
            "ALTER TABLE employee ADD CONSTRAINT selected_passport_owner "
            "FOREIGN KEY (selected_passport_id, employee_id) REFERENCES employee_passport (passport_id, employee_id)",
            "ALTER TABLE employee DROP CONSTRAINT selected_passport_owner",
        ),
        migrations.RunSQL(
            "ALTER TABLE flight_crew ADD CONSTRAINT flight_assignment_crew "
            "FOREIGN KEY (flight_number, crew_id) REFERENCES flight (flight_number, crew_id)",
            "ALTER TABLE flight_crew DROP CONSTRAINT flight_assignment_crew",
        ),
        migrations.RunSQL(
            "ALTER TABLE flight_crew ADD CONSTRAINT flight_assignment_member "
            "FOREIGN KEY (crew_id, employee_id) REFERENCES crew_member (crew_id, employee_id)",
            "ALTER TABLE flight_crew DROP CONSTRAINT flight_assignment_member",
        ),
        migrations.RunSQL(
            "ALTER TABLE ticket ADD CONSTRAINT ticket_seat_flight "
            "FOREIGN KEY (seat_id, flight_number) REFERENCES flight_seat (seat_id, flight_number)",
            "ALTER TABLE ticket DROP CONSTRAINT ticket_seat_flight",
        ),
    ]
