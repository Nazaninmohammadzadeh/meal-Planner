from django.urls import path
from mealApp import views

app_name = 'mealApp'
urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('my_book/', views.MyBookView.as_view(), name='my_book'),
    path('logout/', views.LogoutPageView.as_view(), name='logout'),

    # update_profile path’i profilden once olmali
    path('<str:username>/update_profile/', views.UpdateProfileView.as_view(), name='update_profile'),
    path('profile/<str:username>/', views.ProfileView.as_view(), name='profile'),

    # path('feature_flag/', views.FeatureFlagView.as_view(), name='feature_flag'),

    path('login/', views.LoginPageView.as_view(), name='login'),
    path('register/', views.RegisterPageView.as_view(), name='register'),
    path('<slug:slug>/', views.MealDetailView.as_view(), name='meal_detail'),
    path('<slug:slug>/add_favorite/', views.AddFavoriteView.as_view(), name='add_favorite'),
]

