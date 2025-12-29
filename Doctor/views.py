from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse
from .models import RetetaTrimisa, Doctor, Reteta, NotificareFarmacist
from Medicamente.models import Medicament
from Client.models import Client
from Farmacist.models import Farmacist
import secrets


# 🔐 LOGIN DOCTOR – parolă temporară
def login_doctor(request):
    context = {}

    # PAS 1 — Doctorul introduce numele și apasă „Generează parolă”
    if request.method == "POST" and "genereaza" in request.POST:
        username = request.POST.get("username")

        # If the User exists but there's no Doctor profile, create it so password can be generated.
        from django.contrib.auth.models import User
        user = User.objects.filter(username=username).first()
        if not user:
            context["error"] = "⚠️ Nu există niciun cont cu acest nume de utilizator. Contactează Managerul General."
            return render(request, "Doctor/doctor_login.html", context)

        doctor, created = Doctor.objects.get_or_create(user=user, defaults={'specializare': 'Nedefinit'})
        if created:
            context["success"] = f"✅ Profil de doctor creat automat pentru {username}."

        # generează o parolă temporară sigură
        parola_temp = f"doctor{secrets.randbelow(9999):04d}"
        doctor.user.set_password(parola_temp)
        doctor.user.save()

        context["success"] = f"🔐 Parola temporară a fost generată pentru {username}. Verifică terminalul!"
        context["show_password_form"] = True
        context["username"] = username

        print(f"🔐 Parola temporară pentru {username}: {parola_temp}")  # afișează în consolă parola

        return render(request, "Doctor/doctor_login.html", context)

    # PAS 2 — Doctorul introduce parola temporară
    elif request.method == "POST" and "autentificare" in request.POST:
        username = request.POST.get("username")
        parola = request.POST.get("parola")

        user = authenticate(username=username, password=parola)
        if user is not None:
            login(request, user)
            # Ensure Doctor profile exists and mark as active
            doctor, created = Doctor.objects.get_or_create(user=user, defaults={'specializare': 'Nedefinit'})
            # add an 'activ' attribute if present (model updated) and set True
            try:
                if not getattr(doctor, 'activ', False):
                    doctor.activ = True
                    doctor.save()
            except Exception:
                # in case the field doesn't exist yet, ignore
                pass

            return redirect("dashboard_doctor")
        else:
            context["error"] = "❌ Parolă incorectă."
            context["show_password_form"] = True
            context["username"] = username

    return render(request, "Doctor/doctor_login.html", context)

# 🔓 AUTENTIFICARE DOCTOR
def autentificare_doctor(request):
    if request.method == "POST":
        username = request.POST.get("username")
        parola = request.POST.get("parola")

        user = authenticate(username=username, password=parola)
        if user is not None:
            login(request, user)
            # activate doctor profile on login (if model has `activ`)
            doctor, created = Doctor.objects.get_or_create(user=user, defaults={'specializare': 'Nedefinit'})
            try:
                if not getattr(doctor, 'activ', False):
                    doctor.activ = True
                    doctor.save()
            except Exception:
                pass

            return redirect('dashboard_doctor')
        else:
            return render(request, 'Doctor/doctor_login.html', {'error': '❌ Parolă incorectă.'})

    return redirect('login_doctor')


# 🩺 DASHBOARD DOCTOR – creează rețete
@login_required
def dashboard_doctor(request):
    doctor = Doctor.objects.get(user=request.user)
    medicamente = Medicament.objects.all()
    retete = Reteta.objects.filter(doctor=doctor)

    if request.method == "POST":
        diagnostic = request.POST.get('diagnostic')
        client_id = request.POST.get('client')
        medicamente_ids = request.POST.getlist('medicamente')

        client = Client.objects.get(id=client_id)
        reteta = Reteta.objects.create(
            doctor=doctor,
            client=client,
            diagnostic=diagnostic
        )

        # adaugă medicamentele în rețetă și notifică dacă lipsesc
        for mid in medicamente_ids:
            medicament = Medicament.objects.get(id=mid)
            reteta.medicamente.add(medicament)

            if medicament.stoc == 0:
                # 🔔 Notificare pentru farmacist
                for f in Farmacist.objects.all():
                    NotificareFarmacist.objects.create(
                        farmacist=f,
                        mesaj=f"⚠️ Cerere nouă pentru medicamentul '{medicament.nume}' care nu este în stoc!"
                    )
        reteta.save()

        return render(request, 'Doctor/doctor_dashboard.html', {
            'doctor': doctor,
            'retete': retete,
            'success': f"✅ Rețeta a fost creată cu succes pentru {client.user.username}!"
        })

    clienti = Client.objects.all()
    return render(request, 'Doctor/doctor_dashboard.html', {
        'doctor': doctor,
        'medicamente': medicamente,
        'retete': retete,
        'clienti': clienti
    })


# 📤 TRIMITE REȚETĂ către clienți
@login_required
def trimite_reteta(request, reteta_id):
    doctor = Doctor.objects.get(user=request.user)
    reteta = Reteta.objects.get(id=reteta_id, doctor=doctor)
    clienti = Client.objects.all()

    if request.method == "POST":
        clienti_selectati = request.POST.getlist("clienti")
        try:
            for cid in clienti_selectati:
                client = Client.objects.get(id=cid)
                RetetaTrimisa.objects.create(reteta=reteta, client=client)

            reteta.trimisa = True
            reteta.save()

            # notificăm farmaciștii pentru medicamentele lipsă
            for med in reteta.medicamente.all():
                if med.stoc == 0:
                    for f in Farmacist.objects.all():
                        NotificareFarmacist.objects.create(
                            farmacist=f,
                            mesaj=f"⚠️ Rețeta #{reteta.id} conține medicamentul '{med.nume}' care NU este în stoc!"
                        )

            return redirect('dashboard_doctor')
        except Exception as e:
            # logging for easier debugging
            import logging
            logger = logging.getLogger(__name__)
            logger.exception('Eroare la trimitere rețetă: %s', e)
            return render(request, 'Doctor/trimite_reteta.html', {
                'reteta': reteta,
                'clienti': clienti,
                'error': 'A apărut o eroare la trimiterea rețetei. Verifică datele și încearcă din nou.'
            })

    return render(request, 'Doctor/trimite_reteta.html', {
        'reteta': reteta,
        'clienti': clienti
    })


# 🤖 ASISTENT INTELIGENT – verifică stocul în timp real
@login_required
def verifica_stoc(request):
    """Compatibilitate păstrată: dacă există o potrivire exactă returnează statusul.
    Pentru sugestii folosește `sugestii_medicament` (v. mai jos)."""
    nume = request.GET.get("nume", "")
    if not nume:
        return JsonResponse({"status": "error", "mesaj": "Nume invalid."})

    try:
        medicament = Medicament.objects.get(nume__iexact=nume)
        if medicament.stoc > 0:
            return JsonResponse({"status": "ok", "mesaj": f"{medicament.nume} este disponibil în stoc ✅"})
        else:
            return JsonResponse({"status": "warning", "mesaj": f"{medicament.nume} nu este în stoc ❗"})
    except Medicament.DoesNotExist:
        return JsonResponse({"status": "error", "mesaj": "Medicamentul nu există în baza de date."})


@login_required
def sugestii_medicament(request):
    """Returnează sugestii de medicamente pentru auto-complete.
    Parametru: q - șirul căutat (minim 1 caracter). Returnează JSON cu o listă de obiecte {id, nume, stoc}.
    Caută `nume__icontains=q` și ordonează preferențial cele care încep cu q."""
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'results': []})

    qs = list(Medicament.objects.filter(nume__icontains=q))
    q_low = q.lower()
    # sortează: mai întâi cele care încep cu q, apoi celelalte, și alfabetic
    qs.sort(key=lambda m: (0 if m.nume.lower().startswith(q_low) else 1, m.nume.lower()))

    results = []
    for m in qs[:20]:
        results.append({'id': m.id, 'nume': m.nume, 'stoc': m.stoc})

    return JsonResponse({'results': results})
