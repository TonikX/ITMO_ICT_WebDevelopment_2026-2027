import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tours.models import Tour, Reservation, Review


class Command(BaseCommand):
    help = "Наполнение базы данных начальными демонстрационными данными для ЛР2"

    def handle(self, *args, **options):
        self.stdout.write("Создание пользователей...")

        admin_user, created = User.objects.get_or_create(username="admin", defaults={
            "email": "admin@voyageelite.ru",
            "first_name": "Главный",
            "last_name": "Администратор",
            "is_staff": True,
            "is_superuser": True,
        })
        if created:
            admin_user.set_password("admin123")
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Создан суперпользователь: admin / admin123"))

        client_user, created = User.objects.get_or_create(username="ivan_petrov", defaults={
            "email": "ivan@example.com",
            "first_name": "Иван",
            "last_name": "Петров",
        })
        if created:
            client_user.set_password("ivan123")
            client_user.save()
            self.stdout.write(self.style.SUCCESS("Создан клиент: ivan_petrov / ivan123"))

        client2, created = User.objects.get_or_create(username="elena_smirnova", defaults={
            "email": "elena@example.com",
            "first_name": "Елена",
            "last_name": "Смирнова",
        })
        if created:
            client2.set_password("elena123")
            client2.save()

        self.stdout.write("Создание каталога туров...")

        year = datetime.date.today().year + 1
        tours_data = [
            {
                "title": "Гранд-тур по Италии: Рим, Флоренция, Венеция",
                "agency": "TUI Россия / Fun&Sun",
                "country": "Италия",
                "city": "Рим, Флоренция, Венеция",
                "description": "Классический экскурсионный маршрут по главным сокровищницам мировой культуры: Колизей, Ватикан, галерея Уффици, каналы Венеции. В стоимость включены комфортабельный трансфер, отели 4*, завтраки и русскоговорящий гид.",
                "start_date": datetime.date(year, 6, 10),
                "end_date": datetime.date(year, 6, 20),
                "price": 145000,
                "payment_terms": "Предоплата 30% при бронировании, остаток за 14 дней до вылета.",
                "capacity": 25,
                "image_url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?auto=format&fit=crop&w=800&q=80",
            },
            {
                "title": "Средиземноморский релакс в Кемере: Отель 5* Ultra All Inclusive",
                "agency": "Coral Travel",
                "country": "Турция",
                "city": "Кемер",
                "description": "Премиальный пляжный отдых на первой береговой линии среди реликтовых сосен Таврских гор. Собственный песчано-галечный пляж, SPA-центр, анимация мирового уровня, аквапарк и рестораны а-ля карт.",
                "start_date": datetime.date(year, 7, 5),
                "end_date": datetime.date(year, 7, 15),
                "price": 98000,
                "payment_terms": "100% оплата или беспроцентная рассрочка на 3 месяца.",
                "capacity": 30,
                "image_url": "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=800&q=80",
            },
            {
                "title": "Цветение сакуры и футуризм: Токио, Киото, Осака",
                "agency": "JTB Travel",
                "country": "Япония",
                "city": "Токио",
                "description": "Погружение в гармонию древних храмов и ультрасовременных мегаполисов. Скоростные поезда Синкансэн, чайная церемония в Киото, неоновые улицы Сибуи и вид на гору Фудзи.",
                "start_date": datetime.date(year, 4, 1),
                "end_date": datetime.date(year, 4, 12),
                "price": 285000,
                "payment_terms": "Предоплата 50% при подаче на визу, окончательный расчет за 10 дней.",
                "capacity": 15,
                "image_url": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=800&q=80",
            },
            {
                "title": "Норвежские фьорды: Круиз и треккинг к Языку Тролля",
                "agency": "Nordic Travel Lab",
                "country": "Норвегия",
                "city": "Берген",
                "description": "Захватывающее дух путешествие по самым глубоким фьордам планеты (Нэрей-фьорд и Гейрангер-фьорд), водопады, прогулки по леднику Нигардсбреен и ночевки в аутентичных скандинавских домиках.",
                "start_date": datetime.date(year, 8, 12),
                "end_date": datetime.date(year, 8, 22),
                "price": 210000,
                "payment_terms": "Предоплата 40%, остаток за 20 дней до начала тура.",
                "capacity": 18,
                "image_url": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=80",
            },
            {
                "title": "Огни Дубая и сафари в пустыне",
                "agency": "Pegas Touristik",
                "country": "ОАЭ",
                "city": "Дубай",
                "description": "Роскошный отдых в сердце Эмиратов: подъем на Бурдж-Халифа, джип-сафари по красным дюнам, ужин в бедуинском лагере, прогулка на яхте по Дубай Марина и шопинг в моллах.",
                "start_date": datetime.date(year, 5, 20),
                "end_date": datetime.date(year, 5, 27),
                "price": 115000,
                "payment_terms": "100% предоплата за 5 дней до заезда.",
                "capacity": 25,
                "image_url": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=800&q=80",
            },
            {
                "title": "Легенды Байкала: Ольхон, Тальцы и прозрачный лед",
                "agency": "Байкал-Экспресс",
                "country": "Россия",
                "city": "Иркутск, Ольхон",
                "description": "Уникальное путешествие к чистейшему озеру планеты. Шаманка, катание на хивусах, сибирская баня, местная бурятская кухня и панорамы священного Байкала.",
                "start_date": datetime.date(year, 7, 10),
                "end_date": datetime.date(year, 7, 18),
                "price": 85000,
                "payment_terms": "Предоплата 20%, остаток при заселении.",
                "capacity": 20,
                "image_url": "https://images.unsplash.com/photo-1551845041-63e8e76836ea?auto=format&fit=crop&w=800&q=80",
            },
        ]

        created_tours = []
        for t_data in tours_data:
            tour, _ = Tour.objects.get_or_create(title=t_data["title"], defaults=t_data)
            created_tours.append(tour)

        self.stdout.write("Создание демонстрационных бронирований и отзывов...")

        # Бронирования для отчета продаж по странам
        res1, _ = Reservation.objects.get_or_create(
            tour=created_tours[0],  # Италия
            user=client_user,
            defaults={
                "seats": 2,
                "total_price": created_tours[0].price * 2,
                "status": Reservation.Status.CONFIRMED,
                "customer_phone": "+7 (911) 123-45-67",
                "notes": "Номер для некурящих, высокий этаж.",
            }
        )

        res2, _ = Reservation.objects.get_or_create(
            tour=created_tours[1],  # Турция
            user=client2,
            defaults={
                "seats": 3,
                "total_price": created_tours[1].price * 3,
                "status": Reservation.Status.CONFIRMED,
                "customer_phone": "+7 (921) 987-65-43",
                "notes": "Семейный номер с детской кроваткой.",
            }
        )

        res3, _ = Reservation.objects.get_or_create(
            tour=created_tours[2],  # Япония
            user=client_user,
            defaults={
                "seats": 1,
                "total_price": created_tours[2].price * 1,
                "status": Reservation.Status.PENDING,
                "customer_phone": "+7 (911) 123-45-67",
                "notes": "Нужна консультация по оформлению визы.",
            }
        )

        res4, _ = Reservation.objects.get_or_create(
            tour=created_tours[3],  # Норвегия
            user=client2,
            defaults={
                "seats": 2,
                "total_price": created_tours[3].price * 2,
                "status": Reservation.Status.CONFIRMED,
                "customer_phone": "+7 (921) 987-65-43",
                "notes": "Вегетарианское меню на борту.",
            }
        )

        res5, _ = Reservation.objects.get_or_create(
            tour=created_tours[4],  # ОАЭ
            user=client_user,
            defaults={
                "seats": 2,
                "total_price": created_tours[4].price * 2,
                "status": Reservation.Status.CONFIRMED,
                "customer_phone": "+7 (911) 123-45-67",
                "notes": "Трансфер из аэропорта Дубая.",
            }
        )

        # Отзывы
        Review.objects.get_or_create(
            tour=created_tours[0],
            author=client_user,
            defaults={
                "rating": 10,
                "text": "Потрясающая поездка! Гид во Флоренции - настоящий профессионал своего дела. Отели полностью соответствовали описанию, организация на высшем уровне.",
            }
        )

        Review.objects.get_or_create(
            tour=created_tours[1],
            author=client2,
            defaults={
                "rating": 9,
                "text": "Отличный отель для спокойного семейного отдыха. Море чистейшее, питание разнообразное. Спасибо агентству за помощь в выборе номера!",
            }
        )

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные успешно загружены!"))
