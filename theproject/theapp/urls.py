from django.urls import path, include
from django.contrib import admin
from .views import *

urlpatterns = [
    path('', home, name="home"),
    path("thank-you/", thank_you, name="thank_you"),
    path("register-brand/", register_brand, name="register_brand"),

]