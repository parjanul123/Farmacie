from django.contrib import admin
from .models import ManagerGeneral, PersoanaAutorizata

@admin.register(ManagerGeneral)
class ManagerGeneralAdmin(admin.ModelAdmin):
    list_display = ('user', 'functie')


@admin.register(PersoanaAutorizata)
class PersoanaAutorizataAdmin(admin.ModelAdmin):
    list_display = ('nume', 'email', 'rol', 'parola_temporara', 'activ', 'data_adaugare')
    readonly_fields = ('parola_temporara', 'data_adaugare')
    list_filter = ('rol', 'activ')
    search_fields = ('nume', 'email')
