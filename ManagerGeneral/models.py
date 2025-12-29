from django.db import models
from django.contrib.auth.models import User
import secrets


class ManagerGeneral(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    functie = models.CharField(max_length=100, default="Manager General")

    def __str__(self):
        return f"{self.user.username} - {self.functie}"


class PersoanaAutorizata(models.Model):
    ROLURI = [
        ('doctor', 'Doctor'),
        ('farmacist', 'Farmacist'),
    ]

    nume = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    rol = models.CharField(max_length=20, choices=ROLURI)
    parola_temporara = models.CharField(max_length=20, blank=True)
    activ = models.BooleanField(default=True)
    data_adaugare = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.parola_temporara:
            if self.rol == 'doctor':
                self.parola_temporara = f"doctor{secrets.randbelow(9999):04d}"
            elif self.rol == 'farmacist':
                self.parola_temporara = f"farmacist{secrets.randbelow(9999):04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nume} ({self.rol})"
