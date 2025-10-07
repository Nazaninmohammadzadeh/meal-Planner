#Tüm modellerde Profile.country’e göre otomatik filtreleme yapan Manager
from django.db import models
from .middleware import get_current_country

class CountryManager(models.Manager):
    def get_queryset(self):
        qs = super().get_queryset()
        country = get_current_country()
        if country:
            return qs.filter(user__profile__country=country)
        return qs
    
