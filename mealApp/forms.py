from itertools import count
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from mealApp.models import Profile
from mealPlanner import settings

class RegisterForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm Password", widget=forms.PasswordInput)
    country = forms.ChoiceField(choices=settings.COUNTRIES)

    class Meta:
        model = User
        fields = ['username', 'email', 'password','country']

    def clean_password2(self):
        p1 = self.cleaned_data.get("password")
        p2 = self.cleaned_data.get("password2")
        if p1 != p2:
            raise ValidationError("Passwords don't match")
        return p2


    # def create_user_and_profile(self):
    #     # User oluştur
    #     user = User.objects.create_user(
    #         username=self.cleaned_data['username'],
    #         email=self.cleaned_data['email'],
    #         password=self.cleaned_data['password']
    #     )
    #     # Profile oluştur
    #     from mealApp.models import Profile
    #     Profile.objects.create(user=user)
    #     return user

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'birth_date', 'profile_picture']

    
    def clean_birth_date(self):
        birth_date = self.cleaned_data.get('birth_date')
        if birth_date and birth_date > timezone.now().date():
            raise forms.ValidationError("Birth date cannot be in the future.")
        return birth_date
