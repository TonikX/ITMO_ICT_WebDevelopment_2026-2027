from datetime import timedelta
from django.test import TestCase, Client
from django.utils.timezone import localdate
from django.contrib.auth import get_user_model
from django.core.management import call_command
from .models import Room, Reservation, Review


class BookingTests(TestCase):
    def setUp(self):
        call_command("seed_demo")
        self.room = Room.objects.first()
        self.reserve = f"/rooms/{self.room.pk}/reserve/"
        self.dates = {"start": localdate(), "end": localdate()+timedelta(days=2)}
        self.user = get_user_model().objects.create_user("testguest")
        self.client.force_login(self.user)

    def test_browser(self):
        self.client.logout()
        for url in ("/", "/?page=2", "/?kind=comfort", "/?q=Ладога", "/signup/", "/login/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertNotContains(self.client.get("/?q=Ладога"), "Белые ночи")
        self.assertRedirects(self.client.get(self.reserve), "/login/?next="+self.reserve)
        password = "TestOnly!03295"
        self.assertRedirects(self.client.post("/signup/", dict(username="traveller", password1=password, password2=password)), "/")
        self.client.post("/logout/")
        self.assertRedirects(self.client.post("/login/", dict(username="traveller", password=password)), "/")

    def test_booking(self):
        self.assertEqual(self.client.get(self.reserve).status_code, 200)
        self.assertRedirects(self.client.post(self.reserve, self.dates), "/reservations/")
        stay = Reservation.objects.get()
        self.assertContains(self.client.post(self.reserve, self.dates), "уже занят")
        path = f"/reservations/{stay.pk}/"
        other = Client()
        other.force_login(get_user_model().objects.create_user("other"))
        for action in ("edit/", "cancel/", "review/"):
            self.assertEqual(other.post(path+action, self.dates).status_code, 404)
        self.dates["end"] += timedelta(days=1)
        self.assertRedirects(self.client.post(path+"edit/", self.dates), "/reservations/")
        stay.refresh_from_db()
        self.assertEqual(stay.end, self.dates["end"])
        self.assertRedirects(self.client.post(path+"cancel/"), "/reservations/")
        self.assertFalse(Reservation.objects.exists())

    def test_visit(self):
        self.client.post(self.reserve, self.dates)
        stay = Reservation.objects.get()
        self.assertEqual(self.client.get("/guests/").status_code, 302)
        admin = Client()
        admin.force_login(get_user_model().objects.create_superuser("manager"))
        for url in ("/practice/", "/practice/cars/"):
            self.assertEqual(admin.get(url).status_code, 200)
        for action, status in (("check_in","checked_in"),("check_out","checked_out")):
            admin.post("/admin/bookings/reservation/", {"action": action, "_selected_action":stay.pk})
            stay.refresh_from_db()
            self.assertEqual(stay.status, status)
            self.assertContains(admin.get("/guests/"), "testguest")
        url = f"/reservations/{stay.pk}/review/"
        self.client.post(url, {"rating":11, "text":"Test"})
        self.assertFalse(Review.objects.exists())
        self.assertRedirects(self.client.post(url, {"rating":9, "text":"Хороший номер"}), "/reservations/")
        self.assertContains(self.client.get(f"/rooms/{self.room.pk}/"), "Хороший номер")
