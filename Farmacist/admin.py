from django.contrib import admin
from .models import Farmacist

@admin.register(Farmacist)
class FarmacistAdmin(admin.ModelAdmin):
    list_display = ('user', 'magazin', 'activ', 'parola_temporara')
    readonly_fields = ('parola_temporara',)
    list_filter = ('activ',)
    search_fields = ('user__username', 'magazin')
