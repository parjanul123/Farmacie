from django import forms
from .models import Medicament

class MedicamentForm(forms.ModelForm):
    class Meta:
        model = Medicament
        # include `stoc` so pharmacists can edit stock and price in the edit form
        fields = ['nume', 'producator', 'pret', 'stoc', 'disponibil', 'data_expirarii', 'magazin']


class PharmacistMedicamentForm(forms.ModelForm):
    """Minimal form for pharmacists: name, initial stock (cantitate) and price."""
    cantitate = forms.IntegerField(min_value=0, initial=0, label='Cantitate')

    class Meta:
        model = Medicament
        fields = ['nume', 'pret']

    def save(self, commit=True):
        obj = super().save(commit=False)
        # map cantitate -> stoc
        obj.stoc = self.cleaned_data.get('cantitate', 0)
        if commit:
            obj.save()
        return obj
