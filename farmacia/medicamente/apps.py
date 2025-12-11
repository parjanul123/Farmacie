from django.apps import AppConfig

class MedicamenteConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'medicamente'

    def ready(self):
        import medicamente.signals
