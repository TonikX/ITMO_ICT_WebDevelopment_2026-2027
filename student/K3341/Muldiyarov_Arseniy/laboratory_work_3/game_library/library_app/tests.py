from datetime import timedelta
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APITestCase
from .models import Studio, Genre, Platform, Game, GameGenre, GamePlatform, LibraryEntry


class LibraryAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.user = User.objects.create_user(username='alice', password='Test_Password_712')
        cls.other = User.objects.create_user(username='bob', password='Test_Password_713')
        cls.admin = User.objects.create_user(username='admin_test', password='Test_Password_714', is_staff=True)
        cls.studio = Studio.objects.create(name='Studio A', country='Finland')
        cls.genre = Genre.objects.create(name='Adventure')
        Genre.objects.create(name='Empty genre')
        cls.platform = Platform.objects.create(name='PC')
        cls.platform2 = Platform.objects.create(name='Switch')
        Platform.objects.create(name='Empty platform')
        cls.game = Game.objects.create(studio=cls.studio, title='Test game', description='Description')
        GameGenre.objects.create(game=cls.game, genre=cls.genre)
        cls.release = GamePlatform.objects.create(game=cls.game, platform=cls.platform)
        cls.release2 = GamePlatform.objects.create(game=cls.game, platform=cls.platform2)
        cls.entry = LibraryEntry.objects.create(user=cls.user, game_platform=cls.release,
                                               status='playing', minutes=100, rating=8)
        LibraryEntry.objects.create(user=cls.user, game_platform=cls.release2,
                                    status='playing', minutes=50, rating=10)
        cls.foreign = LibraryEntry.objects.create(user=cls.other, game_platform=cls.release,
                                                 status='playing', minutes=300, rating=6)

    def test_registration_token_me_logout(self):
        password = 'Unique_Safe_2026_test'
        result = self.client.post('/auth/users/', {'username': 'new_player', 'password': password})
        self.assertEqual(result.status_code, 201)
        login = self.client.post('/auth/token/login/', {'username': 'new_player', 'password': password})
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + login.data['auth_token'])
        self.assertEqual(self.client.get('/auth/users/me/').data['username'], 'new_player')
        self.assertEqual(self.client.post('/auth/token/logout/').status_code, 204)
        self.assertEqual(self.client.get('/auth/users/me/').status_code, 401)

    def test_catalog_crud_and_permissions(self):
        self.assertEqual(self.client.get('/api/').status_code, 200)
        self.assertEqual(self.client.get('/api/games/').status_code, 200)
        self.assertEqual(self.client.post('/api/genres/', {'name': 'RPG'}).status_code, 401)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.post('/api/genres/', {'name': 'RPG'}).status_code, 403)
        self.client.force_authenticate(self.admin)
        resp = self.client.post('/api/genres/', {'name': 'RPG'})
        self.assertEqual(resp.status_code, 201)
        url = f"/api/genres/{resp.data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.put(url, {'name': 'Strategy'}).status_code, 200)
        self.assertEqual(self.client.patch(url, {'name': 'Puzzle'}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_nested_relations(self):
        studio = self.client.get(f'/api/studios/{self.studio.pk}/games/').data
        self.assertEqual(studio['games'][0]['title'], self.game.title)
        game = self.client.get(f'/api/games/{self.game.pk}/details/').data
        self.assertEqual(game['genres'][0]['name'], 'Adventure')
        self.assertEqual({row['platform']['name'] for row in game['platforms']}, {'PC', 'Switch'})

    def test_library_access_and_owner(self):
        self.assertEqual(self.client.get('/api/library/').status_code, 401)
        self.client.force_authenticate(self.user)
        self.assertEqual(len(self.client.get('/api/library/').data), 2)
        url = f'/api/library/{self.foreign.pk}/'
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.patch(url, {'minutes': 1}).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_library_crud(self):
        self.client.force_authenticate(self.other)
        response = self.client.post('/api/library/', {
            'game_platform': self.release2.pk, 'status': 'planned', 'user': self.user.pk})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['user'], self.other.pk)
        url = f"/api/library/{response.data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {'status': 'playing', 'minutes': 120}).status_code, 200)
        self.assertEqual(self.client.put(url, {'game_platform': self.release2.pk, 'status': 'completed',
            'minutes': 180, 'rating': 9, 'completed_on': str(timezone.localdate())}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_invalid_entry(self):
        self.client.force_authenticate(self.user)
        url = f'/api/library/{self.entry.pk}/'
        for data in [
            {'rating': 11}, {'minutes': -1}, {'status': 'wrong'}, {'status': 'completed'},
            {'completed_on': str(timezone.localdate())},
            {'status': 'completed', 'completed_on': str(timezone.localdate() - timedelta(days=1))},
        ]:
            with self.subTest(data=data):
                self.assertEqual(self.client.patch(url, data).status_code, 400)
        self.assertEqual(self.client.post('/api/library/', {'game_platform': self.release.pk}).status_code, 400)

    def test_duplicate_links_and_protected_delete(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post('/api/game-genres/', {
            'game': self.game.pk, 'genre': self.genre.pk}).status_code, 400)
        self.assertEqual(self.client.post('/api/game-platforms/', {
            'game': self.game.pk, 'platform': self.platform.pk}).status_code, 400)
        self.assertEqual(self.client.delete(f'/api/game-platforms/{self.release.pk}/').status_code, 409)
        self.assertEqual(self.client.delete(f'/api/games/{self.game.pk}/').status_code, 409)

    def test_analytics(self):
        genres = self.client.get('/api/stats/genres/').data
        self.assertEqual({i['name']: i['game_count'] for i in genres}, {'Adventure': 1, 'Empty genre': 0})
        platforms = self.client.get('/api/stats/platforms/').data
        self.assertEqual({i['name']: i['game_count'] for i in platforms}, {'PC': 1, 'Switch': 1, 'Empty platform': 0})
        popular = self.client.get('/api/stats/popularity/').data[0]
        self.assertEqual(popular['user_count'], 2)
        self.assertEqual(popular['average_rating'], 8)
        self.assertEqual(self.client.get('/api/stats/my/').status_code, 401)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.get('/api/stats/my/').data,
                         [{'status': 'playing', 'game_count': 2, 'total_minutes': 150}])

    def test_database_checks(self):
        for fields in [{'rating': 0}, {'minutes': -1}, {'status': 'bad'},
                       {'status': 'completed'}, {'completed_on': timezone.localdate()}]:
            with self.subTest(fields=fields), self.assertRaises(IntegrityError), transaction.atomic():
                LibraryEntry.objects.filter(pk=self.entry.pk).update(**fields)
