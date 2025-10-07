from itertools import count
from re import M
from django.test import TestCase, Client
from django.contrib.auth.models import User
from ..models import Meal, Profile
import datetime
from django.utils import timezone

class ProfileViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', email='testuser@example.com', password='testpass')
        self.profile = Profile.objects.create(user=self.user, bio='Test bio', country='US', birth_date='2000-01-01')
         # Kullanıcı ile giriş yap
        self.client.login(username='testuser', password='testpass')

    def test_profile_view(self):
        response = self.client.get(f'/mealApp/profile/{self.user.username}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test bio')
        self.assertContains(response, 'testuser')
        self.assertEqual(response.context['profile'].country, 'US')
        self.assertEqual(response.context['profile'].birth_date, datetime.date(2000, 1, 1))
        # self.assertEqual(response.context['profile'].profile_picture,None)

    def test_profile_update_view_future_birth_date(self):
        response = self.client.post(
            f'/mealApp/{self.user.username}/update_profile/',
            {'bio': 'New bio', 'birth_date': timezone.now().date() + timezone.timedelta(days=1)}
        )
        self.assertContains(response, "Birth date cannot be in the future")

    def test_profile_update_view_valid_data(self):
        response = self.client.post(
            f'/mealApp/{self.user.username}/update_profile/',
            {'bio': 'New bio', 'birth_date': '1990-01-01', 'country': 'US'}
        )
        self.assertEqual(response.status_code, 302)  # Redirect on success
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.bio, 'New bio')
        self.assertEqual(self.profile.birth_date, datetime.date(1990, 1, 1))
        self.assertEqual(self.profile.country, 'US')

    def test_profile_view_unauthenticated(self):
        self.client.logout()
        response = self.client.get(f'/mealApp/profile/{self.user.username}/')
        self.assertEqual(response.status_code, 302)  # Redirect to login

class HomeViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', email='testuser@example.com', password='testpass')
        self.meal= Meal.objects.create(
            name='Test Meal',
            slug='test-meal',
            description='Test Description',
            date=timezone.now().date(),
            user=self.user
        )

         # Kullanıcı ile giriş yap
        self.client.login(username='testuser', password='testpass')

    def test_home_view(self):
        response = self.client.get('/mealApp/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'testuser')
        #django list view meal yerine model_name_list olarak queryset geri verir o yuzden meal_list yazdik
        self.assertIn('meal_list', response.context)
        self.assertIn('page_obj', response.context)
        self.assertIn('is_paginated', response.context)     
        self.assertIn('paginator', response.context)

class LoginPageViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', email='testuser@example.com', password='testpass')
        self.client.login(username='testuser', password='testpass')

    def test_login_page_view_authenticated(self):
        response = self.client.get('/login/')
        self.assertEqual(response.status_code, 302)  
        self.assertEqual(response.url, '/mealApp/')  

    def test_login_page_view_unauthenticated(self):
        self.client.logout()
        response = self.client.get('/login/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Login')

    def test_login_invalid_credentials_shows_error_message(self):
        self.client.logout()
         # Geçersiz kimlik bilgileri ile giriş yapmayı dene
         # follow=True ile yönlendirmeleri takip et
        response = self.client.post('/login/', {
            'username': 'wronguser',
            'password': 'wrongpass'
        }, follow=True)

        #normalde status kod burada logine yeniden redirect ettigimiz icin 302 olur ama follow=True dedigimiz icin 200 oluyor,bu 200 de form_invalid oldugu sayfadir

        self.assertEqual(response.status_code, 200)

        # messages framework'teki mesajları çek
        messages = list(response.context['messages'])
        self.assertTrue(any("Invalid username or password" in str(m) for m in messages))


    


