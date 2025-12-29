from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Creează un cont de farmacist temporar cu parolă random'

    def handle(self, *args, **kwargs):
        username = "farmacist"
        password = f"farmacist{random.randint(1000, 9999)}"

        # Șterge contul vechi dacă există
        User.objects.filter(username=username).delete()

        # Creează contul nou
        user = User.objects.create_user(username=username, password=password, is_staff=True)
        user.is_superuser = True
        user.save()

        self.stdout.write(self.style.SUCCESS("✅ Cont FARMACIST activat"))
        self.stdout.write(self.style.WARNING(f"🔐 Username: {username}"))
        self.stdout.write(self.style.WARNING(f"🔑 Parolă temporară: {password}"))
        self.stdout.write(self.style.HTTP_INFO("⚠️ Parola este valabilă doar cât e utilizatorul logat."))
