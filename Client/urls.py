from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_client, name='register_client'),
    path('login/', views.login_client, name='login_client'),
    path('dashboard/', views.dashboard_client, name='dashboard_client'),
    path('cumpara/<int:medicament_id>/', views.cumpara_medicament, name='cumpara_medicament'),
    path('adauga-in-cos/<int:medicament_id>/', views.adauga_in_cos, name='adauga_in_cos'),
    path('adauga-in-cos-ajax/', views.adauga_in_cos_ajax, name='adauga_in_cos_ajax'),
    path('cos/', views.cos_client, name='cos_client'),
    path('cos-json/', views.cos_json, name='cos_json'),
    path('finalizeaza-cos/', views.finalizeaza_cos, name='finalizeaza_cos'),
    path('sterge-cos/<int:comanda_id>/', views.sterge_din_cos, name='sterge_din_cos'),
    path('solicita-ajutor/', views.solicita_farmacist, name='solicita_farmacist'),
]
