from django import forms
from django.contrib.auth.models import User
from Farmacist.models import Farmacist
from Doctor.models import Doctor
import secrets

class AdaugaFarmacistForm(forms.Form):
    username = forms.CharField(label="Nume utilizator", max_length=150)

    def save(self):
        username = self.cleaned_data['username']

        # Creează user-ul în Django
        user = User.objects.create_user(username=username)
        parola_temp = f"farmacist{secrets.randbelow(9999):04d}"
        user.set_password(parola_temp)
        user.save()

        # Creează farmacistul legat de acel user
        farmacist = Farmacist.objects.create(user=user)
        print(f"✅ Farmacist adăugat: {username} | Parolă temporară: {parola_temp}")
        return farmacist


class AdaugaDoctorForm(forms.Form):
    username = forms.CharField(label="Nume utilizator", max_length=150)
    specializare = forms.CharField(label="Specializare", max_length=100)

    def save(self):
        username = self.cleaned_data['username']
        specializare = self.cleaned_data['specializare']

        # Creează user-ul
        user = User.objects.create_user(username=username)
        parola_temp = f"doctor{secrets.randbelow(9999):04d}"
        user.set_password(parola_temp)
        user.save()

        # Creează doctorul
        doctor = Doctor.objects.create(user=user, specializare=specializare)
        print(f"✅ Doctor adăugat: {username} ({specializare}) | Parolă temporară: {parola_temp}")
        return doctor
