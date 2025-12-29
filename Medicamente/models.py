from django.db import models
from django.contrib.auth.models import User


class Magazin(models.Model):
    nume = models.CharField(max_length=100)
    descriere = models.TextField(blank=True)

    def __str__(self):
        return self.nume


class Medicament(models.Model):
    magazin = models.ForeignKey(Magazin, on_delete=models.CASCADE, related_name="medicamente")
    nume = models.CharField(max_length=100)
    descriere = models.TextField(blank=True)
    producator = models.CharField(max_length=100)
    pret = models.DecimalField(max_digits=10, decimal_places=2)
    stoc = models.PositiveIntegerField(default=0)
    data_expirarii = models.DateField()
    disponibil = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nume} ({self.magazin.nume})"
