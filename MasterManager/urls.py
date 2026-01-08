from django.contrib import admin
from django.urls import path, include
from authentication import views as authviews
from . import views as MasterManager

# MasterManager URL Configuration
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', authviews.SignupPage, name='signup'),
    path('login/', authviews.LoginPage, name='login'),
    path('home/', authviews.HomePage, name='home'), 
    path('logout/', authviews.LogoutPage, name='logout'),
    path('collaboration/', include('collaboration.urls')),
]