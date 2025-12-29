from django.contrib import admin
from .models import Doctor, Reteta

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'specializare', 'activ')
    list_filter = ('activ', 'specializare')

admin.site.register(Reteta)
