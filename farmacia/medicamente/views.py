from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.conf import settings
from .models import ParolaTemporara
import secrets


def home_redirect(request):
    return redirect('autentificare')


def inregistrare_sau_login(request):
    if request.method == "POST":
        email = request.POST.get('email')

        if not email:
            return render(request, 'autentificare.html', {'error': 'Introdu o adresă de email validă.'})

        user = User.objects.filter(email=email).first()

        if user:
            parola_temp = ParolaTemporara.objects.filter(user=user).first()

            if parola_temp and parola_temp.a_fost_trimisa:
                print(f"📩 Parola existentă pentru {user.email}: {parola_temp.parola_generata}")
                return render(request, 'login_cu_parola.html', {'email': email})

            # generează o nouă parolă pentru utilizatorul existent
            parola_random = secrets.token_urlsafe(8)
            user.set_password(parola_random)
            user.save()

            ParolaTemporara.objects.update_or_create(
                user=user,
                defaults={'parola_generata': parola_random, 'a_fost_trimisa': True}
            )

            print(f"🔐 Parola temporară pentru {user.email}: {parola_random}")
            return render(request, 'login_cu_parola.html', {'email': email})

        else:
            # utilizator nou
            username = email.split('@')[0]
            parola_random = secrets.token_urlsafe(8)

            user = User.objects.create_user(username=username, email=email, password=parola_random)

            # ✅ îi dăm drepturi de admin pentru test
            user.is_staff = True
            user.is_superuser = True
            user.save()

            ParolaTemporara.objects.create(user=user, parola_generata=parola_random, a_fost_trimisa=True)

            print(f"🆕 Cont creat pentru {user.email}, parolă temporară: {parola_random}")

            return render(request, 'login_cu_parola.html', {'email': email})

    return render(request, 'autentificare.html')


def autentificare_cu_parola(request):
    if request.method == "POST":
        email = request.POST.get('email')
        parola = request.POST.get('parola')

        user = User.objects.filter(email=email).first()
        if not user:
            return render(request, 'login_cu_parola.html', {'error': 'Emailul nu există în sistem.'})

        user_auth = authenticate(username=user.username, password=parola)
        if user_auth:
            login(request, user_auth)
            return redirect('/admin/')  # ✅ duce în pagina de admin
        else:
            return render(request, 'login_cu_parola.html', {'error': 'Parolă incorectă.'})

    return redirect('autentificare')
