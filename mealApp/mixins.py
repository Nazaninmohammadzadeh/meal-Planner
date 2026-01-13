from django.http import Http404
from .middleware import get_current_country

class CountryMixin:

  country_field_name='user__profile__country'
  
  def get_queryset(self):
      qs = super().get_queryset()
      country = get_current_country()
      if country:
          filter_kwargs = {self.country_field_name: country}
          return qs.filter(**filter_kwargs)
      return qs
  
  def get_object(self, queryset=None):
        # Sadece DetailView gibi tekil objelerde çalışır
        obj = super().get_object(queryset)
        country = get_current_country()
        obj_country = getattr(obj.user.profile, "country", None)

        if obj_country != country:
            raise Http404("Bu ülkeye ait veri bulunamadı.")
        return obj