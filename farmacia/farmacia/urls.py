from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('', include('medicamente.urls')),  # 👈 pagina principală (email + login)
    path('admin/', admin.site.urls),        # 👈 doar după ce userul are parola
]
