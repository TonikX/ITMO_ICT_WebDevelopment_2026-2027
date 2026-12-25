from demo import seed
from school.models import Assignment, Lesson, Room


def populate():
    seed()
    rooms = {r.number: r for r in Room.objects.all()}
    for code, subject, number, slots in [
        ("7А", "Информатика", "201", [(2, 3), (4, 1), (5, 3)]),
        ("7А", "Математика", "101", [(1, 1), (2, 2), (3, 1), (4, 3), (5, 2)]),
        ("7Б", "Физика", "201", [(2, 1), (3, 3), (5, 1)]),
        ("7Б", "Информатика", "201", [(1, 3), (3, 2), (4, 2)]),
    ]:
        course = Assignment.objects.get(term__code=code, term__year=2026,
                                        term__quarter=2, subject__name=subject)
        for day, period in slots:
            Lesson.objects.get_or_create(assignment=course, weekday=day, period=period,
                                         defaults={"room": rooms[number]})
