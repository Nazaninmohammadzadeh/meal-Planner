from itertools import count
from multiprocessing import context
from pyexpat import model
import re
from urllib import response
from django.conf import settings
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse, reverse_lazy
from sqlalchemy import Update
from sympy import use
from torch import ge
from django.core.exceptions import ValidationError

from mealApp.middleware import get_current_country
from mealApp.mixins import CountryMixin
from .models import Meal, FavoriteMeal, Profile
from django.http import Http404, HttpResponse, JsonResponse, HttpResponseRedirect
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required 
from django.contrib.auth.models import User
from django.contrib.auth import logout
from django.core.paginator import Paginator
from .services import create_user_profile, update_user_profile 
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic.edit import CreateView, UpdateView
from django.views import View
from django.views.generic.edit import FormView
from .forms import  RegisterForm,ProfileForm
from django.db import connection, transaction
from silk.profiling.profiler import silk_profile


# @login_required(login_url='/login')
# def home(request):
#     meals = Meal.objects.all().order_by('-date')
#     paginator = Paginator(meals, 5)  # Sayfa başına 5 yemek
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)
#     return render(request, 'mealApp/home.html', {'page_obj': page_obj})

#list view default olarak icinde object_list barindirir,ve bu bir queryset dir.listview da paginator ve page_obj gtanimlidir zaten.
#countryMixin kullansaydik loginmixinden sonra countryMixin yazardik

class HomeView(LoginRequiredMixin, ListView):
    login_url = '/login'
    model = Meal
    template_name = 'mealApp/home.html'
    #bununla biz default object_list i degistiriyoruz
    #context_object_name = 'page_obj'
    paginate_by = 5

    def get_queryset(self):
       return Meal.objects.all().order_by('-date')
    
    def get_context_data(self, **kwargs):
        feature_flag=getattr(settings, 'ENABLE_NEW_FEATURE', False)
        context = super().get_context_data(**kwargs)
        context['feature_flag'] = feature_flag
        return context

# @login_required(login_url='/login')
# def meal_detail(request, slug):
#     meal = get_object_or_404(Meal, slug=slug)
#     return render(request, 'mealApp/meal_detail.html', {'meal': meal})
class MealDetailView(LoginRequiredMixin, DetailView):
    login_url = '/login'
    model = Meal
    template_name = 'mealApp/meal_detail.html'
    context_object_name = 'meal'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_object(self, queryset=None): 
        if queryset is None: 
            queryset = Meal.objects.all() 
        slug=self.kwargs.get(self.slug_url_kwarg) 
        return get_object_or_404(queryset, slug=slug)



    #mixin kulansaydik bu fink boyle olacakti 
    # def get_object(self):
    #     obj = super().get_object()
    #     country = get_current_country()
    #     if country and obj.user.profile.country != country:
    #         raise Http404("Bu ülkeye ait bir kayıt bulunamadı.")
    #     return obj


# @login_required(login_url='/login')
# def my_book(request):
#     my_books = Meal.objects.filter(user=request.user)  # Replace with actual user-specific data retrieval
#     paginator = Paginator(my_books, 2)  # Sayfa başına 5 yemek
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)
#     return render(request, 'mealApp/my_book.html', {'page_obj': page_obj})
class MyBookView(LoginRequiredMixin, ListView):
    login_url = '/login'
    model = Meal
    template_name = 'mealApp/my_book.html'
    paginate_by = 2
    ordering = ['-date']

    def get_queryset(self):
        return Meal.objects.filter(user=self.request.user)

# @login_required(login_url='/login')
# def add_favorite(request, slug):
#     meal = get_object_or_404(Meal, slug=slug)
#     # Assuming you have a FavoriteMeal model to track favorites
#     add,created = FavoriteMeal.objects.get_or_create(user=request.user, meal=meal)
#     if created:
#         messages.success(request, f"{meal.name} has been added to your favorites.")
#     else:
#         messages.info(request, f"{meal.name} is already in your favorites.")
#     return redirect('mealApp:meal_detail', slug=meal.slug)
class AddFavoriteView(LoginRequiredMixin,  View):
    login_url = '/login'

    def post(self, request, slug):
        meal = get_object_or_404(Meal.objects.all(), slug=slug)
        add, created = FavoriteMeal.objects.get_or_create(user=request.user, meal=meal)
        if created:
            messages.success(request, f"{meal.name} has been added to your favorites.")
        else:
            messages.info(request, f"{meal.name} is already in your favorites.")
        return redirect('mealApp:meal_detail', slug=meal.slug)

class ProfileView(LoginRequiredMixin, DetailView):
    login_url = '/login'
    model = Profile
    template_name = 'mealApp/profile.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        if queryset is None:
            queryset = Profile.objects.select_related('user')
         # URL’deki username parametresine göre objeyi al
        username = self.kwargs.get("username")
        return get_object_or_404(queryset, user__username=username, country=get_current_country())



# class ProfileView(LoginRequiredMixin,UpdateView):
#     login_url = '/login'
#     model = Profile
#     template_name = 'mealApp/profile.html'
#     context_object_name = 'profile'
#     form_class = ProfileForm

#     def get_object(self, queryset=None):
#         if queryset is None:
#             queryset = Profile.objects.select_related('user')
#          # URL’deki username parametresine göre objeyi al
#         username = self.kwargs.get("username")
#         return get_object_or_404(queryset, user__username=username)

#     def get_success_url(self):
#         messages.success(self.request, "Profil güncellendi")
#         return reverse('mealApp:profile', kwargs={'username': self.request.user.username})




# @login_required(login_url='/login')
# def update_profile(request, username):
#     if request.method == "POST":
#         update_user_profile(
#             username=username,
#             bio=request.POST.get("bio"),
#             birth_date=request.POST.get("birth_date"),
#             profile_picture=request.FILES.get("profile_picture"),
#         )
#         messages.success(request, "Profil güncellendi")
#         return redirect("mealApp:profile", username=request.user.username)
#     return render(request, "profile.html", {"profile": request.user.profile})

# @login_required(login_url='/login')
# def update_profile(request, username):
#     with transaction.atomic():  # Tüm işlemler atomik blok içinde
#         profile = get_object_or_404(Profile, user__username=username)
#         if request.method == "POST":
#             form = ProfileForm(request.POST, request.FILES, instance=profile)
#             if form.is_valid():
#                 form.save()
#                 messages.success(request, "Profil güncellendi")
#                 return redirect("mealApp:profile", username=request.user.username)
#         else:
#             form = ProfileForm(instance=profile)
#         return render(request, "mealApp/profile.html", {"form": form, "profile": profile})

class UpdateProfileView(LoginRequiredMixin, UpdateView):
    
        login_url = '/login'
        model = Profile
        fields = ['bio', 'birth_date', 'profile_picture']
        template_name = 'mealApp/profile.html'
        context_object_name = 'profile'
        success_url = reverse_lazy('mealApp:profile')

        def get_object(self, queryset=None):
            if queryset is None:
                queryset = Profile.objects.select_related('user')
            # URL’deki username parametresine göre objeyi al
            username = self.kwargs.get("username")
            return get_object_or_404(queryset, user__username=username, country=get_current_country())
        
        def form_valid(self, form):
            with transaction.atomic():  # Tüm işlemler atomik blok içinde
                messages.success(self.request, "Profil güncellendi")
                return super().form_valid(form)
        
        def get_success_url(self):
            return reverse_lazy('mealApp:profile', kwargs={'username': self.object.user.username})





# def login_page(request):
#     if request.method == "POST":

#         try:
#             username = request.POST.get('username')
#             password = request.POST.get('password')
#             user_obj = User.objects.filter(username=username )
#             if not user_obj.exists():
#                 messages.error(request, "Username not found")
#                 return redirect('/login/')
#             user_obj = authenticate(username=username, password=password)
#             if user_obj:
#                 login(request, user_obj)
#                 return redirect('mealApp:home')
#             messages.error(request, "Wrong Password")
#             return redirect('/login/')
#         except Exception as e:
#             messages.error(request, "Something went wrong")
#             return redirect('/register/')
#     return render(request, "mealApp/login.html")

# class FeatureFlagView(View):
#     def get(self, request, *args, **kwargs):
#         feature_enabled = getattr(settings, 'ENABLE_NEW_FEATURE', False)
#         return render(request, 'mealApp/feature_flag.html', {'feature_enabled': feature_enabled})





class LoginPageView(LoginView):
    template_name = 'mealApp/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse('mealApp:home')
    
    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password")
        return super().form_invalid(form)



#register page for user
# def register_page(request):
#     if request.method == "POST":
#         try:
#             username = request.POST['username']
#             email = request.POST['email']
#             password = request.POST['password']
#             user, profile = create_user_profile(username, email, password)
#             messages.success(request, "Account created")
#             return redirect('/login')
#         except Exception as e:
#             messages.error(request, "Something went wrong")
#             return redirect('/register')
#     return render(request, "mealApp/register.html")

"""class RegisterPageView(FormView):
    template_name = 'mealApp/register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('mealApp:login')
    def form_valid(self, form):
        form.create_user_and_profile()
        messages.success(self.request, "Account created")
        return super().form_valid(form)"""

#register sayfasini createview ile de yapabiliriz.CreateView= formview+ModelFormMixin ,bu view da otomatik olarak form.save() var o yuzden elimizle bir form yazip onda db kaydetme islemi yapmamiza gerek yok.ama bu 1 model icin calisir birden fazla model icin yazmak istersek o modeli elimizle yazariz(Profil modeli gibi)

class RegisterPageView (CreateView):
    model= User
    fields = ["username", "password", "email"]
    template_name = 'mealApp/register.html'
    success_url = reverse_lazy('mealApp:login')

    def form_valid(self, form):
        try:
            with transaction.atomic():  # <-- tüm işlemler burada atomik
                user = form.save(commit=False)
                user.set_password(form.cleaned_data["password"])
                user.save()

                country = self.request.POST.get("country", "TR")
                Profile.objects.create(user=user, country=country)

                messages.success(self.request, "Account created")
            return super().form_valid(form)
        except Exception as e:
            form.add_error(None, f"Registration failed: {str(e)}")
            return self.form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["countries"] = settings.COUNTRIES
        return context
    
    

class LogoutPageView(LoginRequiredMixin,LogoutView):
    login_url = '/login'
    next_page = reverse_lazy('login')


    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        storage = messages.get_messages(request)
        for _ in storage:  # tüm mesajları consume et
            pass
        return response
    


# class DebugView( ListView):
#     model = Meal
#     template_name = 'mealApp/debug.html'
#     context_object_name = 'meals'

#     @silk_profile(name='debug_profile')
#     def dispatch(self, *args, **kwargs):
#         return super().dispatch(*args, **kwargs)

#     def get_queryset(self):
#         response=Meal.objects.select_related('user').only("name", "user__username").all().order_by('-date')
#         return response


    
    # #sorgu sayisini gormek icin(Query count)
    # def render_to_response(self, context, **response_kwargs):
    #     for meal in context['meals']:
    #         _ = meal.user.username  # bu her meal için queryyi tetikler
    #     print("Total queries:", len(connection.queries))
    #     return super().render_to_response(context, **response_kwargs)
