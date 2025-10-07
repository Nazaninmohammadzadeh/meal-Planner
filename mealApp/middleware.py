# mealApp/middleware.py
import threading

_country_local = threading.local()

def get_current_country():
    return getattr(_country_local, "country", None)

class CountryMiddleware:
    """
    Session'daki country bilgisini thread-local'de saklar
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        country = None
        # Güvenli şekilde user kontrolü
        if hasattr(request, "user") and request.user.is_authenticated:
            # Profile var mı kontrol et
            if hasattr(request.user, "profile"):
                country = request.user.profile.country

        _country_local.country = country
        response = self.get_response(request)
        return response
