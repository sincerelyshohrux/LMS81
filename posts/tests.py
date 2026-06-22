from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from .models import Course, Lesson


class CourseAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

        self.course = Course.objects.create(
            title='Django kursi',
            description='DRF o\'rganamiz',
            created_by=self.user
        )

    # ✅ GET — barcha kurslar
    def test_get_course_list(self):
        url = reverse('course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    # ✅ GET — bitta kurs
    def test_get_course_detail(self):
        url = reverse('course-detail', kwargs={'pk': self.course.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Django kursi')

    # ✅ POST — yangi kurs yaratish
    def test_create_course(self):
        url = reverse('course-list')
        data = {'title': 'Python kursi', 'description': 'Python o\'rganamiz'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Course.objects.count(), 2)

    # ✅ PUT — kursni yangilash
    def test_update_course(self):
        url = reverse('course-detail', kwargs={'pk': self.course.pk})
        data = {'title': 'Yangilangan kurs', 'description': 'Yangi tavsif'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, 'Yangilangan kurs')

    # ✅ DELETE — kursni o'chirish
    def test_delete_course(self):
        url = reverse('course-detail', kwargs={'pk': self.course.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Course.objects.count(), 0)

    # ❌ Token yo'q — 401
    def test_unauthenticated_request(self):
        self.client.credentials()
        url = reverse('course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # ❌ Bo'sh title — 400
    def test_create_course_empty_title(self):
        url = reverse('course-list')
        data = {'title': '', 'description': 'Tavsif bor'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LessonAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser2', password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

        self.course = Course.objects.create(
            title='Django kursi',
            description='Tavsif',
            created_by=self.user
        )
        self.lesson = Lesson.objects.create(
            title='1-dars',
            content='Django haqida',
            order=1,
            course=self.course
        )

    # ✅ GET — darslar ro'yxati
    def test_get_lesson_list(self):
        url = reverse('lesson-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # ✅ POST — yangi dars
    def test_create_lesson(self):
        url = reverse('lesson-list')
        data = {
            'title': '2-dars',
            'content': 'Models haqida',
            'order': 2,
            'course': self.course.pk
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)

    # ✅ Custom action — kurs darslarini olish
    def test_course_lessons_action(self):
        url = reverse('course-lessons', kwargs={'pk': self.course.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)