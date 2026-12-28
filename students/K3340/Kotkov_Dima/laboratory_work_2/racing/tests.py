from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Race, Entry, Review, Result


class RacingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("one")
        self.other = User.objects.create_user("two")
        self.race = Race.objects.create(
            title="Кубок", track="Нева", date=timezone.localdate()
        )
        self.page = f"/race/{self.race.pk}/"
        self.data = dict(
            name="Иван", team="Маяк", car="GT", bio="Пилот", experience=3, category="B"
        )
        self.entry = Entry.objects.create(user=self.user, race=self.race, **self.data)
        self.url = f"/entry/{self.entry.pk}/"

    def test_owner(self):
        self.client.force_login(self.user)
        self.client.post(self.page + "enter/", self.data)
        self.assertEqual(Entry.objects.count(), 1)
        self.client.post(self.url + "edit/", dict(self.data, name="Пётр"))
        self.assertContains(self.client.get("/mine/"), "Пётр")
        self.client.post(self.url + "delete/")
        self.assertFalse(Entry.objects.exists())

    def test_other(self):
        self.client.force_login(self.other)
        for action in ["edit/", "delete/"]:
            self.assertEqual(
                self.client.post(self.url + action, self.data).status_code, 404
            )
        self.client.post(self.page + "enter/", self.data)
        self.assertTrue(Entry.objects.filter(user=self.other).exists())

    def test_result(self):
        self.client.force_login(self.other)
        data = dict(heat=1, seconds="92.014", place=2)
        self.assertEqual(self.client.post(self.url + "result/", data).status_code, 403)
        self.other.is_staff = True
        self.other.save()
        self.client.post(self.url + "result/", data)
        self.client.post(self.url + "result/", data)
        self.assertEqual(Result.objects.count(), 1)
        self.assertContains(self.client.get(self.page), "92.014")
        self.client.post(
            f"/result/{Result.objects.get().pk}/edit/", dict(data, place=1)
        )
        self.assertEqual(Result.objects.get().place, 1)

    def test_reviews(self):
        data = dict(text="Вопрос", kind="race", rating=11)
        self.assertEqual(self.client.post(self.page, data).status_code, 403)
        self.client.force_login(self.user)
        self.client.post(self.page, data)
        self.assertFalse(Review.objects.exists())
        self.client.post(self.page, dict(data, rating=10))
        self.assertEqual(Review.objects.get().author, self.user)

    def test_search(self):
        for i in range(7):
            Race.objects.create(
                title=f"Race {i}", track="AB", date=timezone.localdate()
            )
        response = self.client.get("/?q=AB&stage=open")
        self.assertContains(response, "page=2&amp;q=AB&amp;stage=open")
        self.assertContains(self.client.get("/?q=AB&stage=open&page=2"), "Race 6")
        self.assertNotContains(response, "Кубок")
