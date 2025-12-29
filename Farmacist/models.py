from django.db import models
from django.contrib.auth.models import User
import secrets


class Farmacist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    magazin = models.CharField(max_length=255, blank=True)
    activ = models.BooleanField(default=False)
    parola_temporara = models.CharField(max_length=20, blank=True)

    def save(self, *args, **kwargs):
        if not self.parola_temporara:
            self.parola_temporara = f"farmacist{secrets.randbelow(9999):04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Farmacist: {self.user.username}"
