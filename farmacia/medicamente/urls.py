from django.urls import path
from . import views

urlpatterns = [
    path('', views.inregistrare_sau_login, name='autentificare'),
    path('login/', views.autentificare_cu_parola, name='login_cu_parola'),
]
