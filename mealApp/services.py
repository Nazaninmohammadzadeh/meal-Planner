from django.contrib.auth.models import User
from .models import Profile

def create_user_profile(username, email, password):
    user = User.objects.create_user(username=username, email=email, password=password)
    profile = Profile.objects.create(user=user)
    return user, profile

def update_user_profile(username, bio=None, birth_date=None, profile_picture=None):
    profile = Profile.objects.get(user__username=username)
    if bio is not None:
        profile.bio = bio
    if birth_date is not None:
        profile.birth_date = birth_date
    if profile_picture is not None:
        profile.profile_picture = profile_picture
    profile.save()
    return profile