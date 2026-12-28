from datetime import date

from django.core.management.base import BaseCommand

from conferences.models import Conference, Topic, Venue


class Command(BaseCommand):
    help = "Create sample venues, topics, and scientific conferences."

    def handle(self, *args, **options):
        topics = {
            name: Topic.objects.get_or_create(name=name)[0]
            for name in (
                "Искусственный интеллект",
                "Биоинформатика",
                "Сетевые технологии",
                "Цифровая гуманитаристика",
            )
        }
        venues = {
            "Санкт-Петербургский научный центр": Venue.objects.get_or_create(
                name="Санкт-Петербургский научный центр",
                defaults={
                    "address": "Санкт-Петербург, Университетская набережная, 1",
                    "description": "Конференц-залы и пространство для научных дискуссий.",
                },
            )[0],
            "ИТМО Хайпарк": Venue.objects.get_or_create(
                name="ИТМО Хайпарк",
                defaults={
                    "address": "Санкт-Петербург, Кронверкский проспект, 49",
                    "description": "Площадка для технологических и междисциплинарных мероприятий.",
                },
            )[0],
        }

        samples = (
            {
                "slug": "ai-research-2027",
                "title": "AI Research: методы и приложения",
                "venue": venues["ИТМО Хайпарк"],
                "start_date": date(2027, 4, 12),
                "end_date": date(2027, 4, 14),
                "description": "Конференция о современных методах искусственного интеллекта, машинного обучения и их применении.",
                "participation_conditions": "Для участия с докладом отправьте название и аннотацию через форму регистрации.",
                "topics": ("Искусственный интеллект", "Сетевые технологии"),
            },
            {
                "slug": "bioinformatics-forum-2027",
                "title": "Форум по вычислительной биологии",
                "venue": venues["Санкт-Петербургский научный центр"],
                "start_date": date(2027, 6, 3),
                "end_date": date(2027, 6, 5),
                "description": "Обмен результатами исследований в биоинформатике, анализе геномов и медицинских данных.",
                "participation_conditions": "Принимаются исследовательские доклады и постерные сообщения.",
                "topics": ("Биоинформатика",),
            },
            {
                "slug": "digital-humanities-2027",
                "title": "Цифровые методы в гуманитарных науках",
                "venue": venues["ИТМО Хайпарк"],
                "start_date": date(2027, 9, 20),
                "end_date": date(2027, 9, 22),
                "description": "Междисциплинарная конференция по цифровым архивам, корпусам и вычислительным методам исследования культуры.",
                "participation_conditions": "Укажите исследовательский вопрос, методы и основные результаты в аннотации.",
                "topics": ("Цифровая гуманитаристика", "Искусственный интеллект"),
            },
        )

        created_count = 0
        for sample in samples:
            topic_names = sample.pop("topics")
            conference, created = Conference.objects.get_or_create(
                slug=sample["slug"],
                defaults=sample,
            )
            if created:
                conference.topics.set(topics[name] for name in topic_names)
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data ready: {created_count} conferences added."
            )
        )
