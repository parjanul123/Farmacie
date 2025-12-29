from django import forms
from .models import Farmacist

class FarmacistForm(forms.ModelForm):
    class Meta:
        model = Farmacist
        fields = ['magazin', 'activ']  # doar ce poate modifica farmacistul
        labels = {
            'magazin': 'Numele farmaciei',
            'activ': 'Activ în sistem',
        }
