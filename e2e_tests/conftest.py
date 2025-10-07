import pytest
from sympy import im

import mealApp

@pytest.fixture
def create_test_user(django_user_model):
    user = django_user_model.objects.create_user(
        username="testuser",
        email="test@example.com",
        password="testpass"
    )
    return user
@pytest.fixture
def create_test_profile(create_test_user,db):
    from mealApp.models import Profile
    profile ,created= Profile.objects.get_or_create(user=create_test_user)
    profile.birth_date = "1990-01-01"
    profile.save()
    return profile
