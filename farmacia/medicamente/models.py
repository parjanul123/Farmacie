from django.db import models
from django.contrib.auth.models import User    

class Medicament(models.Model):
    nume = models.CharField(max_length=100)
    producator = models.CharField(max_length=100)
    pret = models.DecimalField(max_digits=10, decimal_places=2)
    disponibil = models.BooleanField(default=True)
    data_expirarii = models.DateField()

    def __str__(self):
        return f"{self.nume} ({self.producator})"

class ParolaTemporara(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    parola_generata = models.CharField(max_length=100, default='parola_temp')
    a_fost_trimisa = models.BooleanField(default=False)
    prima_logare = models.BooleanField(default=False)
    data_generare = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {'Trimisă' if self.a_fost_trimisa else 'Netimisă'}"

class UserDevice(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField(unique=True)
    device_name = models.CharField(max_length=200)
    last_login_success = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.email} ({self.device_name})"
