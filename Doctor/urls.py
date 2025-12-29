from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_doctor, name='login_doctor'),
    path('autentificare/', views.autentificare_doctor, name='autentificare_doctor'),
    path('dashboard/', views.dashboard_doctor, name='dashboard_doctor'),
    path('trimite-reteta/<int:reteta_id>/', views.trimite_reteta, name='trimite_reteta'),
    path('verifica-stoc/', views.verifica_stoc, name='verifica_stoc'),
    path('sugestii-medicament/', views.sugestii_medicament, name='sugestii_medicament'),
]
  