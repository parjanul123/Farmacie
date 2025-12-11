from django.contrib import admin
from .models import Medicament, ParolaTemporara

# Personalizare afișare medicamente în admin
@admin.register(Medicament)
class MedicamentAdmin(admin.ModelAdmin):
    list_display = ('nume', 'producator', 'pret', 'disponibil', 'data_expirarii')
    list_filter = ('disponibil', 'producator')
    search_fields = ('nume', 'producator')
    ordering = ('nume',)
    list_per_page = 20  # opțional, pentru paginare

# Înregistrare model pentru parole temporare
@admin.register(ParolaTemporara)
class ParolaTemporaraAdmin(admin.ModelAdmin):
    list_display = ('user', 'parola_generata', 'data_generare', 'a_fost_trimisa', 'prima_logare')
    readonly_fields = ('data_generare',)
    ordering = ('-data_generare',)