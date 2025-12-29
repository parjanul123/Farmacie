from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_manager, name='dashboard_manager'),
    path('adauga-farmacist/', views.adauga_farmacist, name='adauga_farmacist'),
    path('adauga-doctor/', views.adauga_doctor, name='adauga_doctor'),
    path('sterge-farmacist/<int:pk>/', views.sterge_farmacist, name='sterge_farmacist'),
    path('sterge-doctor/<int:pk>/', views.sterge_doctor, name='sterge_doctor'),
]
