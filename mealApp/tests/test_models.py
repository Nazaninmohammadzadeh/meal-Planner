from itertools import count
from django.test import TestCase
from django.contrib.auth.models import User
from sympy import N
from ..models import Meal, Profile, FavoriteMeal
from django.utils import timezone
from django.core.exceptions import ValidationError
from ..forms import ProfileForm


class MealModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')

    def test_meal_creation(self):
        meal = Meal.objects.create(
            user=self.user,
            name='Test Meal',
            description='This is a test meal.',
            date=timezone.now().date()
        )
        self.assertEqual(meal.name, 'Test Meal')
        self.assertEqual(meal.description, 'This is a test meal.')
        self.assertEqual(meal.user.username, 'testuser')
        self.assertEqual(str(meal), f'{meal.name} on {meal.date} for {self.user.username}')

    def test_slug_generation(self):
        meal1 = Meal.objects.create(
            user=self.user,
            name='Test Meal',
            description='First meal.',
            date=timezone.now().date()
        )
        meal2 = Meal.objects.create(
            user=self.user,
            name='Test Meal',
            description='Second meal with same name.',
            date=timezone.now().date()
        )
        self.assertEqual(meal1.slug, 'test-meal')
        self.assertEqual(meal2.slug, 'test-meal-1')    

    def test_favorite_meal_creation(self):
        meal = Meal.objects.create(
            user=self.user,
            name='Favorite Meal',
            description='This is a favorite meal.',
            date=timezone.now().date()
        )
        favorite = FavoriteMeal.objects.create(user=self.user, meal=meal)
        self.assertEqual(favorite.user.username, 'testuser')
        self.assertEqual(favorite.meal.name, 'Favorite Meal')
        self.assertEqual(str(favorite), f'{self.user.username} likes {meal.name}')

class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass', email='testuser@example.com')

    def test_profile_creation(self):
        profile = Profile.objects.create(
            user=self.user,
            bio='This is a test bio.',
            country='US',
            profile_picture=None
        )
        self.assertEqual(profile.user.username, 'testuser')
        self.assertEqual(profile.bio, 'This is a test bio.')
        self.assertEqual(profile.country, 'US')
        self.assertIsNone(profile.birth_date)
        self.assertEqual(profile.profile_picture,None)
        self.assertEqual(str(profile), f'Profile of {self.user.username}')


    def test_birth_date_future_invalid(self):
        future_date = timezone.now().date() + timezone.timedelta(days=1)
        profile = Profile(user=self.user, birth_date=future_date)
        with self.assertRaises(ValidationError):
            profile.full_clean()  # clean() metodu burada çalışır

    def test_form_birth_date_future_invalid(self):
      data = {'bio': 'Test', 'birth_date': timezone.now().date() + timezone.timedelta(days=1)}
      form = ProfileForm(data=data)
      self.assertFalse(form.is_valid())
      self.assertIn('birth_date', form.errors)        

