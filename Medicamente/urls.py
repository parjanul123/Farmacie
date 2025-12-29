from django.urls import path
from . import views

app_name = 'medicamente'

urlpatterns = [
    path('', views.lista_medicamente, name='lista_medicamente'),
    path('adauga/', views.adauga_medicament, name='adauga_medicament'),
    path('editeaza/<int:pk>/', views.editeaza_medicament, name='editeaza_medicament'),
    path('adauga-stoc/<int:pk>/', views.adauga_stoc, name='adauga_stoc'),
    path('scade-stoc/<int:pk>/', views.scade_stoc, name='scade_stoc'),
    path('sterge/<int:pk>/', views.sterge_medicament, name='sterge_medicament'),
]
