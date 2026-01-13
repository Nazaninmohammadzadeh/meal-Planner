from calendar import c
from django.conf import settings
from django.db import models
from django.contrib.auth.models import User #settings.AUTH_USER_MODEL kullanilmasi daha iyidir
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from mealApp.managers import CountryManager


class CountryFilteredModel(models.Model):
    objects = CountryManager()     # filtrelenmemiş global erişim
    #by_country = CountryManager()    # session.country’ya göre filtreli

    class Meta:
        abstract = True  # DB’de tablo oluşmaz


class Meal(CountryFilteredModel):
    #user=models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True) #settings.AUTH_USER_MODEL kullanilmasi daha iyidir
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=100,default="default")
    description = models.TextField(blank=True,default="default")
    date = models.DateField(default=timezone.now)
    slug = models.SlugField(blank=True,null=True,unique=True)
    #save() de slugify yapmak gerine slug= models.AutoSlugField(populate_from='name', unique=True) da kullanılabilir.Bu durumda save() metoduna gerek kalmaz.
    

    def __str__(self):
        return f"{self.name} on {self.date} for {self.user.username}"
    

    def save(self, *args, **kwargs):
        # Eğer slug boşsa veya None ise otomatik oluştur
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            # Aynı slug varsa -1, -2… ekle
            while Meal.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)


class FavoriteMeal(CountryFilteredModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.username} likes {self.meal.name}"
    
class Profile(CountryFilteredModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True, default="")
    birth_date = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    country = models.CharField(max_length=2,choices=settings.COUNTRIES,default=settings.DEFAULT_COUNTRY)
    

    def __str__(self):
        return f"Profile of {self.user.username}"
    
    def clean(self):
        if self.birth_date and self.birth_date > timezone.now().date():
            raise ValidationError({"birth_date": "Birth date cannot be in the future."})