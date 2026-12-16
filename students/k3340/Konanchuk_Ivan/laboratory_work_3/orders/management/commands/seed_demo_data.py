import os
from datetime import datetime, timedelta, timezone as dt_timezone

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from orders.models import Material, PartModel, Printer, PrintJob, PrintOrder, PrintOrderItem, UserProfile
from orders.permissions import OPERATORS_GROUP_NAME


class Command(BaseCommand):
    help = "Добавить демонстрационные данные в локальную учебную базу print_studio."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Очистить заказы, модели, принтеры и материалы перед заполнением (только для print_studio).",
        )

    def handle(self, *args, **options):
        config = connection.settings_dict
        if (connection.vendor != "postgresql" or config["HOST"] not in {"127.0.0.1", "localhost", "::1"}
                or config["NAME"] != "print_studio"):
            raise CommandError("Ожидается локальная учебная PostgreSQL с именем print_studio.")
        password = os.environ.get("DEMO_PASSWORD", "DemoOnly123!")
        if not password:
            raise CommandError("DEMO_PASSWORD пуст.")

        User = get_user_model()
        demo_usernames = {"demo_client", "demo_client_2", "demo_operator", "demo_operator_2"}

        with transaction.atomic():
            if options["reset"]:
                PrintJob.objects.all().delete()
                PrintOrderItem.objects.all().delete()
                PrintOrder.objects.all().delete()
                PartModel.objects.all().delete()
                Printer.objects.all().delete()
                Material.objects.all().delete()
                User.objects.filter(is_staff=False, is_superuser=False).exclude(
                    username__in=demo_usernames,
                ).delete()
                self.stdout.write("Учебная база print_studio очищена перед заполнением.")

            group = Group.objects.select_for_update().get(name=OPERATORS_GROUP_NAME)
            user_specs = [
                (
                    "demo_client", "Лёня", "Завозной", "lenya.zavoznoy@printstudio.test",
                    "+7 (000) 111-22-33", "@lenya_zavoz", "Завозит срочные 3D-макеты за час до дедлайна",
                ),
                (
                    "demo_client_2", "Аня", "Мирная", "anya.mirnaya@printstudio.test",
                    "+7 (000) 222-33-44", "@anya_mirnaya", "Печатает аккуратные прототипы без суеты",
                ),
                (
                    "demo_operator", "Иван", "Конанчук", "operator@printstudio.test",
                    "+7 (000) 000-33-40", "@konanchuk_3d", "Ведущий оператор цеха 3D-печати",
                ),
                (
                    "demo_operator_2", "Бобёр", "Хмурый", "bober.hmury@printstudio.test",
                    "+7 (000) 333-44-55", "@bober_hmury", "Оператор ночной смены, следит за слоями строго",
                ),
            ]
            users = {}
            for name, first, last, email, phone, tg, bio in user_specs:
                user, created = User.objects.get_or_create(
                    username=name,
                    defaults={"first_name": first, "last_name": last, "email": email},
                )
                operator = name.startswith("demo_operator")
                if user.is_staff or user.is_superuser or not user.is_active:
                    raise CommandError(f"Конфликт с существующей учётной записью {name}.")
                if not operator and user.groups.filter(pk=group.pk).exists():
                    raise CommandError(f"У клиента {name} уже есть права оператора.")
                user.first_name = first
                user.last_name = last
                user.email = email
                if not user.check_password(password):
                    user.set_password(password)
                user.save()
                if operator:
                    user.groups.add(group)
                UserProfile.objects.update_or_create(
                    user=user,
                    defaults={"phone": phone, "telegram": tg, "bio": bio},
                )
                users[name] = user
                self.stdout.write(f"{name} ({first} {last}): {'оператор' if operator else 'клиент'}, {'создан' if created else 'обновлён'}")

            client = users["demo_client"]
            client_2 = users["demo_client_2"]
            operator = users["demo_operator"]
            operator_2 = users["demo_operator_2"]

            materials = [Material.objects.get_or_create(name=name)[0] for name in ("PLA", "PETG", "ABS", "TPU")]
            printers = []
            for name, dimensions in (
                ("Prusa MK4", (250, 210, 220, 200)),
                ("Prusa Mini+", (180, 180, 180, 120)),
                ("Bambu Lab P1S", (256, 256, 256, 500)),
            ):
                width, depth, height, speed = dimensions
                printer, _ = Printer.objects.get_or_create(
                    name=name,
                    defaults=dict(width_mm=width, depth_mm=depth, height_mm=height, max_speed_mm_s=speed),
                )
                printers.append(printer)

            models = []
            for name, fmt, size, layer, infill in (
                ("Корпус датчика", "STL", (120, 60, 40), "0.20", 20),
                ("Крышка корпуса", "3MF", (120, 60, 15), "0.16", 30),
                ("Крепление кабеля", "OBJ", (45, 30, 25), "0.16", 40),
            ):
                model, _ = PartModel.objects.get_or_create(
                    owner=client,
                    file_url=f"https://files.printstudio.test/demo/{fmt.lower()}/{name.lower().replace(' ', '_')}.{fmt.lower()}",
                    defaults=dict(
                        name=name, file_format=fmt, width_mm=size[0], depth_mm=size[1],
                        height_mm=size[2], layer_height_mm=layer, infill_percent=infill,
                    ),
                )
                models.append(model)

            anya_model, _ = PartModel.objects.get_or_create(
                owner=client_2,
                file_url="https://files.printstudio.test/demo/stl/podstavka_dlya_chashki.stl",
                defaults=dict(
                    name="Подставка для чашки", file_format="STL", width_mm=95, depth_mm=95,
                    height_mm=12, layer_height_mm="0.20", infill_percent=25,
                ),
            )
            mk4, _, p1s = printers

            for index, status in enumerate(PrintOrder.Status.values):
                start = datetime(2026, 12, 11 + index, 9, tzinfo=dt_timezone.utc)
                end = start + timedelta(hours=3)
                order, created = PrintOrder.objects.get_or_create(
                    client=client,
                    created_at=start,
                    defaults=dict(
                        status=status,
                        operator=operator if index else None,
                        completed_at=end if index == 2 else None,
                    ),
                )
                if created:
                    item = order.items.create(part_model=models[index], material=materials[index], quantity=3)
                    if index == 1:
                        item.jobs.create(
                            printer=p1s, status=PrintJob.Status.COMPLETED,
                            planned_qty=1, estimated_duration_min=120,
                            started_at=start + timedelta(minutes=15), finished_at=start + timedelta(hours=2),
                            printed_qty=1,
                        )
                        if not mk4.jobs.filter(status=PrintJob.Status.PRINTING).exists():
                            item.jobs.create(
                                printer=mk4, status=PrintJob.Status.PRINTING,
                                planned_qty=1, estimated_duration_min=240,
                                started_at=timezone.now() - timedelta(minutes=110),
                                finished_at=None, printed_qty=0,
                            )
                    elif index == 2:
                        item.jobs.create(
                            printer=p1s, status=PrintJob.Status.COMPLETED,
                            planned_qty=3, estimated_duration_min=180,
                            started_at=start + timedelta(minutes=10), finished_at=end,
                            printed_qty=3,
                        )
                self.stdout.write(f"Заказ {order.pk}: {order.status} ({'создан' if created else 'найден'})")

            # Заказ Ани Мирной в работе у Бобра Хмурого для демонстрации блокировки чужого заказа
            foreign_start = datetime(2026, 12, 14, 11, tzinfo=dt_timezone.utc)
            foreign_order, created = PrintOrder.objects.get_or_create(
                client=client_2,
                created_at=foreign_start,
                defaults=dict(status=PrintOrder.Status.IN_PROGRESS, operator=operator_2),
            )
            if created:
                foreign_order.items.create(part_model=anya_model, material=materials[0], quantity=2)
            self.stdout.write(f"Заказ {foreign_order.pk} (Бобёр Хмурый): {foreign_order.status} ({'создан' if created else 'найден'})")
