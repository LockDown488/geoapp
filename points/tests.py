from django.contrib.auth.models import User
from django.contrib.gis.geos import Point as GEOSPoint
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Point, Message


class PointAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

        self.point1 = Point.objects.create(
            name="Эйфелева башня",
            location=GEOSPoint(2.2945, 48.8584, srid=4326),
            owner=self.user
        )
        self.point2 = Point.objects.create(
            name="Лувр",
            location=GEOSPoint(2.3376, 48.8606, srid=4326),
            owner=self.user
        )
        self.point3 = Point.objects.create(
            name="Кремль",
            location=GEOSPoint(37.6175, 55.7520, srid=4326),
            owner=self.user
        )

    def test_create_point(self):
        data = {
            'name': 'Тестовая точка',
            'latitude': 50.0,
            'longitude': 30.0
        }
        response = self.client.post('/api/points/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Point.objects.count(), 4)
        self.assertEqual(response.data['name'], 'Тестовая точка')
        self.assertEqual(float(response.data['latitude']), 50.0)
        self.assertEqual(float(response.data['longitude']), 30.0)

    def test_create_point_without_auth(self):
        self.client.force_authenticate(user=None)
        data = {
            'name': 'Точка',
            'latitude': 50.0,
            'longitude': 30.0
        }
        response = self.client.post('/api/points/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_search_points_in_radius(self):
        params = {
            'latitude': 48.8584,
            'longitude': 2.2945,
            'radius': 5
        }
        response = self.client.get('/api/points/search/', params)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        names = [point['name'] for point in response.data]
        self.assertIn('Эйфелева башня', names)
        self.assertIn('Лувр', names)
        self.assertNotIn('Кремль', names)

    def test_search_points_small_radius(self):
        params = {
            'latitude': 48.8584,
            'longitude': 2.2945,
            'radius': 0.1
        }
        response = self.client.get('/api/points/search/', params)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Эйфелева башня')

    def test_search_points_without_params(self):
        response = self.client.get('/api/points/search/')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_search_points_invalid_params(self):
        params = {
            'latitude': 'string',
            'longitude': 2.2945,
            'radius': 5
        }
        response = self.client.get('/api/points/search/', params)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MessageAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

        self.point1 = Point.objects.create(
            name="Эйфелева башня",
            location=GEOSPoint(2.2945, 48.8584, srid=4326),
            owner=self.user
        )
        self.point2 = Point.objects.create(
            name="Кремль",
            location=GEOSPoint(37.6175, 55.7520, srid=4326),
            owner=self.user
        )

        self.message1 = Message.objects.create(
            point=self.point1,
            author=self.user,
            text="Красивое место!"
        )
        self.message2 = Message.objects.create(
            point=self.point1,
            author=self.user,
            text="Много туристов"
        )

    def test_create_message(self):
        data = {
            'point': self.point1.id,
            'text': 'Тестовое сообщение'
        }
        response = self.client.post('/api/points/messages/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Message.objects.count(), 3)
        self.assertEqual(response.data['text'], 'Тестовое сообщение')

    def test_create_message_invalid_point(self):
        data = {
            'point': 999,
            'text': 'Тестовое сообщение'
        }
        response = self.client.post('/api/points/messages/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('point', response.data)

    def test_create_message_without_auth(self):
        self.client.force_authenticate(user=None)
        data = {
            'point': self.point1.id,
            'text': 'Сообщение'
        }
        response = self.client.post('/api/points/messages/', data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_search_messages_in_radius(self):
        params = {
            'latitude': 48.8584,
            'longitude': 2.2945,
            'radius': 1000
        }
        response = self.client.get('/api/points/messages/search/', params)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_search_messages_small_radius(self):
        params = {
            'latitude': 48.8584,
            'longitude': 2.2945,
            'radius': 1
        }
        response = self.client.get('/api/points/messages/search/', params)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        params = {
            'latitude': 0.0,
            'longitude': 0.0,
            'radius': 1
        }
        response = self.client.get('/api/points/messages/search/', params)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
