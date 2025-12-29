from django.apps import AppConfig

class FarmacistConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'Farmacist'

    def ready(self):
        import Farmacist.signals
