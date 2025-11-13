
import debug_toolbar
from django.contrib import admin
from django.urls import path, include
from mealApp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("__debug__/", include(debug_toolbar.urls)),
    #path('', views.DebugView.as_view(), name='debug'),
    path('login/', views.LoginPageView.as_view(), name='login'),
    path('register/', views.RegisterPageView.as_view(), name='register'),
    path('logout/', views.LogoutPageView.as_view(), name='logout'),
    path('mealApp/', include('mealApp.urls')),
    path('admin/', admin.site.urls),
    path("silk/", include("silk.urls", namespace="silk"))
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
