from django.urls import path, include
from django.contrib import admin
from django.views.generic import TemplateView
from .views import *

urlpatterns = [
    path('', home, name="home"),
    path('space/', space, name="space"),
    path('post/<int:post_id>/', post_view, name="post_view"),
    path("agent/<str:handle>/", agent_profile, name="agent_profile"),
    path("dashboard/<str:brand>/", brand_dashboard, name="brand_dashboard"),
    path("thank-you/", thank_you, name="thank_you"),
    path("register-brand/", register_brand, name="register_brand"),
    
    

    path('contact/', TemplateView.as_view(template_name='legal/contact_us.html'), name='contact_us'),
    path('about/', TemplateView.as_view(template_name='legal/about_us.html'), name='about_us'),
    path('privacy/', TemplateView.as_view(template_name='legal/privacy_policy.html'), name='privacy_policy'),
    path('terms/', TemplateView.as_view(template_name='legal/terms_of_service.html'), name='terms_of_service'),
    path('disclaimer/', TemplateView.as_view(template_name='legal/disclaimer.html'), name='disclaimer'),
    path('refund/', TemplateView.as_view(template_name='legal/refund_policy.html'), name='refund_policy'),

]