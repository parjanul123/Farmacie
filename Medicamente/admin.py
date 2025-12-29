from django.contrib import admin
from .models import Medicament, Magazin

@admin.register(Magazin)
class MagazinAdmin(admin.ModelAdmin):
    list_display = ('nume', 'descriere')
    search_fields = ('nume',)


@admin.register(Medicament)
class MedicamentAdmin(admin.ModelAdmin):
    list_display = ('nume', 'producator', 'pret', 'disponibil', 'data_expirarii', 'magazin')
    list_filter = ('disponibil', 'producator', 'magazin')
    search_fields = ('nume', 'producator')
    ordering = ('nume',)
    list_per_page = 20
