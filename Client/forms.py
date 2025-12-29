from django import forms
from django.contrib.auth.models import User
from .models import SolicitareFarmacist
from django.utils.text import slugify

class RegisterForm(forms.Form):
    nume = forms.CharField(label='Nume complet', max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Acest email este deja folosit.")
        return email

    def _generate_username(self):
        # Try to create a 'safe' username from the provided name, fallback to email local-part
        name = self.cleaned_data.get('nume', '') or ''
        base = slugify(name).replace('-', '') if name.strip() else self.cleaned_data['email'].split('@')[0]
        base = base[:140]
        username = base or 'user'
        i = 0
        while User.objects.filter(username=username).exists():
            i += 1
            username = (base + str(i))[:150]
        return username

    def save(self):
        username = self._generate_username()
        email = self.cleaned_data['email']
        password = self.cleaned_data['password']
        name = self.cleaned_data.get('nume', '')
        first_name = ''
        last_name = ''
        if name:
            parts = name.split()
            first_name = parts[0]
            last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''

        user = User.objects.create_user(username=username, email=email, password=password,
                                        first_name=first_name, last_name=last_name)
        return user


class SolicitareFarmacistForm(forms.ModelForm):
    class Meta:
        model = SolicitareFarmacist
        fields = ['mesaj']
        widgets = {
            'mesaj': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Descrie problema ta...'})
        }
