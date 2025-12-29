from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),  # acces la panoul de administrare

    # Aplicațiile principale
    path('client/', include('Client.urls')),
    path('doctor/', include('Doctor.urls')),
    path('farmacist/', include('Farmacist.urls')),
    path('medicamente/', include('Medicamente.urls')),
    path('manager/', include('ManagerGeneral.urls')),


    path('', RedirectView.as_view(url='/farmacist/login/', permanent=False)),
]

