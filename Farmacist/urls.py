from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_farmacist, name='login_farmacist'),
    path('dashboard/', views.dashboard_farmacist, name='dashboard_farmacist'),
    path('adauga-medicament/', views.adauga_medicament, name='adauga_medicament'),
    path('solicitari/', views.solicitari_farmacist, name='solicitari_farmacist'),
    path('ultime-solicitari/', views.ultime_solicitari, name='ultime_solicitari'),

    # endpoints pentru preluare / închidere și chat
    path('preia-solicitare/', views.preia_solicitare, name='preia_solicitare'),
    path('inchide-solicitare/', views.inchide_solicitare, name='inchide_solicitare'),
    path('mesaje-solicitare/<int:solicitare_id>/', views.mesaje_solicitare, name='mesaje_solicitare'),
    path('trimite-mesaj-solicitare/', views.trimite_mesaj_solicitare, name='trimite_mesaj_solicitare'),
]
