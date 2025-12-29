from django.db import models
from django.contrib.auth.models import User
from Medicamente.models import Medicament
from Doctor.models import Reteta


class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    adresa = models.CharField(max_length=255)
    telefon = models.CharField(max_length=20)

    def __str__(self):
        return self.user.username


class Comanda(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    medicament = models.ForeignKey(Medicament, on_delete=models.CASCADE)
    cantitate = models.PositiveIntegerField(default=1)
    data = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default="În procesare")

    def __str__(self):
        return f"Comandă #{self.id} - {self.client.user.username}"


class SolicitareFarmacist(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    mesaj = models.TextField()
    data = models.DateTimeField(auto_now_add=True)
    rezolvat = models.BooleanField(default=False)
    # farmacistul care a preluat solicitarea (poate fi null până este preluată)
    preluat_de = models.ForeignKey('Farmacist.Farmacist', null=True, blank=True, on_delete=models.SET_NULL, related_name='solicitari_preluate')

    def __str__(self):
        return f"Solicitare de la {self.client.user.username}"


class SolicitareMesaj(models.Model):
    """Mesaje simple asociate unei solicitări (chat)."""
    solicitare = models.ForeignKey(SolicitareFarmacist, on_delete=models.CASCADE, related_name='mesaje')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    mesaj = models.TextField()
    data = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mesaj #{self.id} pentru solicitare {self.solicitare.id} de la {self.sender.username}"
