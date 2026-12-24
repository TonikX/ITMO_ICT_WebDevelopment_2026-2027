from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import ReadingRoom


class ReadingRoomTests(APITestCase):
    url = '/api/library/rooms/'

    def setUp(self):
        self.client.force_authenticate(get_user_model().objects.create_user('librarian'))
        self.room = {'number': 12, 'name': 'Периодика', 'capacity': 40}

    def test_create_room_before_books_arrive(self):
        response = self.client.post(self.url, self.room, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        room = ReadingRoom.objects.get(pk=response.data['id'])
        self.assertFalse(room.book_allocations.exists())
        detail = self.client.get(f'{self.url}{room.pk}/')
        self.assertEqual(detail.data, {**self.room, 'id': room.pk, 'current_readers_count': 0})

    def test_number_is_unique(self):
        ReadingRoom.objects.create(**self.room)
        response = self.client.post(self.url, {**self.room, 'name': 'Архив'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('number', response.data)

    def test_all_room_fields_required(self):
        for field in self.room:
            with self.subTest(field=field):
                data = self.room.copy()
                del data[field]
                response = self.client.post(self.url, data, format='json')
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(field, response.data)
