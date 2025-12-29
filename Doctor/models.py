from django.db import models
from django.contrib.auth.models import User


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specializare = models.CharField(max_length=100)
    activ = models.BooleanField(default=False)

    def __str__(self):
        return f"Dr. {self.user.username} ({self.specializare})"


class Reteta(models.Model):
    doctor = models.ForeignKey('Doctor.Doctor', on_delete=models.CASCADE)
    client = models.ForeignKey('Client.Client', on_delete=models.CASCADE)  # 👈 folosim referință prin string
    medicamente = models.ManyToManyField('Medicamente.Medicament')  # 👈 tot string
    diagnostic = models.CharField(max_length=255, blank=True)
    data_emiterii = models.DateTimeField(auto_now_add=True)
    trimisa = models.BooleanField(default=False)

    def __str__(self):
        return f"Rețetă #{self.id} - {self.client.user.username}"


class NotificareFarmacist(models.Model):
    farmacist = models.ForeignKey('Farmacist.Farmacist', on_delete=models.CASCADE)  # 👈 string path
    mesaj = models.TextField()
    data = models.DateTimeField(auto_now_add=True)
    citita = models.BooleanField(default=False)

    def __str__(self):
        return f"Notificare pentru {self.farmacist.user.username} ({'citită' if self.citita else 'necitită'})"


class RetetaTrimisa(models.Model):
    reteta = models.ForeignKey('Doctor.Reteta', on_delete=models.CASCADE)  # 👈 self reference corectă
    client = models.ForeignKey('Client.Client', on_delete=models.CASCADE)
    data_trimiterii = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rețetă {self.reteta.id} trimisă către {self.client.user.username}"
