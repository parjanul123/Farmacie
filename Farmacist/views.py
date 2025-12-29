from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Farmacist
from .forms import FarmacistForm
from Doctor.models import NotificareFarmacist
from Medicamente.models import Medicament
from Client.models import SolicitareFarmacist   # 👈 AICI E IMPORTANT
import secrets

from functools import wraps
from Medicamente.forms import MedicamentForm


def farmacist_required(view_func):
    """Decorator: permite accesul doar utilizatorilor care au un profil Farmacist."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login_farmacist')
        # Ensure the user has a Farmacist profile (activation is managed by Manager).
        if not hasattr(request.user, 'farmacist'):
            return render(request, 'Manager/acces_refuzat.html', {
                'motiv': 'Acces restricționat: doar farmaciștii pot accesa această pagină.'
            })
        # Allow access even if the profile is not activated; dashboard will show a warning.
        return view_func(request, *args, **kwargs)
    return _wrapped


# 🟢 LOGIN FARMACIST – verifică dacă există și generează parolă temporară
def login_farmacist(request):
    context = {}
    # propagate next parameter so form can POST it back
    context['next'] = request.GET.get('next') or request.POST.get('next') or None

    # PAS 1: farmacistul introduce numele pentru generare parolă
    if request.method == "POST" and "genereaza" in request.POST:
        username = request.POST.get("username")

        # If a Django User exists but there's no Farmacist profile, create it so we can
        # generate a temporary password for the pharmacist.
        from django.contrib.auth.models import User
        user = User.objects.filter(username=username).first()
        if not user:
            context["error"] = "⚠️ Nu există niciun cont cu acest nume de utilizator. Contactează Managerul General."
            return render(request, "Farmacist/farmacist_login.html", context)

        farmacist, created = Farmacist.objects.get_or_create(user=user)
        if created:
            # activate temporarily so the pharmacist can log in immediately
            farmacist.activ = True
            farmacist.save()
            context["success"] = f"✅ Profil de farmacist creat automat pentru {username} (activat temporar)."

        # generează parola temporară
        parola_temp = f"farmacist{secrets.randbelow(9999):04d}"
        farmacist.user.set_password(parola_temp)
        farmacist.user.save()

        context["success"] = f"🔐 Parola temporară a fost generată pentru {username}. Verifică terminalul!"
        context["show_password_form"] = True
        context["username"] = username

        print(f"🔐 Parola temporară pentru {username}: {parola_temp}")  # vezi în consolă parola

        return render(request, "Farmacist/farmacist_login.html", context) 

    # PAS 2: autentificare cu parola generată
    elif request.method == "POST" and "autentificare" in request.POST:
        username = request.POST.get("username")
        parola = request.POST.get("parola")

        user = authenticate(username=username, password=parola)
        if user is not None:
            login(request, user)
            # ensure Farmacist profile exists and mark as active on successful login
            from django.contrib.auth.models import User
            farmacist, created = Farmacist.objects.get_or_create(user=user)
            if not farmacist.activ:
                farmacist.activ = True
                farmacist.save()

            # respect the `next` parameter if present
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect("dashboard_farmacist")
        else:
            context["error"] = "❌ Parolă incorectă."
            context["show_password_form"] = True
            context["username"] = username

    return render(request, "Farmacist/farmacist_login.html", context)



# 🟢 AUTENTIFICARE FARMACIST – verifică parola introdusă (fallback)
def autentificare_farmacist(request):
    if request.method == "POST":
        username = request.POST.get("username")
        parola = request.POST.get("parola")

        user = authenticate(username=username, password=parola)
        if user is not None:
            login(request, user)
            # Activate pharmacist profile on successful authentication
            farmacist, created = Farmacist.objects.get_or_create(user=user)
            if not farmacist.activ:
                farmacist.activ = True
                farmacist.save()

            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('dashboard_farmacist')
        else:
            return render(request, 'Farmacist/farmacist_login.html', {
                'error': '❌ Parolă incorectă. Reîncearcă sau cere o nouă parolă temporară.'
            })

    return redirect('login_farmacist')



# 🟢 DASHBOARD FARMACIST – vizualizare medicamente
@login_required
@farmacist_required
def dashboard_farmacist(request):
    """Pagina principală a farmacistului."""
    farmacist = Farmacist.objects.get(user=request.user)
    medicamente = Medicament.objects.all()
    solicitari = SolicitareFarmacist.objects.all().order_by('-data')

    return render(request, 'Farmacist/farmacist_dashboard.html', {
        'farmacist': farmacist,
        'medicamente': medicamente,
        'solicitari': solicitari
    })


@login_required
def solicitari_farmacist(request):
    """Listă solicitări trimise de clienți către farmacist."""
    solicitari = SolicitareFarmacist.objects.all().order_by('-data')
    return render(request, 'Farmacist/farmacist_solicitari.html', {'solicitari': solicitari})


@login_required
def ultime_solicitari(request):
    """Returnează ultimele solicitări în format JSON (folosit de polling JS pentru 'real-time')."""
    qs = SolicitareFarmacist.objects.all().order_by('-data')[:20]
    results = []
    for s in qs:
        results.append({
            'id': s.id,
            'client': s.client.user.username,
            'mesaj': s.mesaj,
            'data': s.data.strftime('%d.%m.%Y %H:%M'),
            'preluat_de': s.preluat_de.user.username if s.preluat_de else None,
            'rezolvat': s.rezolvat
        })
    return JsonResponse({'results': results})


# (moved earlier)


@login_required
@farmacist_required
def adauga_medicament(request):
    """Adaugă un medicament nou în baza de date (acces doar pentru farmacist)."""
    if request.method == "POST":
        form = MedicamentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard_farmacist')
    else:
        form = MedicamentForm()

    return render(request, 'Medicamente/adauga_medicament.html', {'form': form})



# 🟢 ACTUALIZARE PROFIL FARMACIST
@login_required
def actualizeaza_profil(request):
    farmacist = Farmacist.objects.get(user=request.user)
    form = FarmacistForm(request.POST or None, instance=farmacist)
    if form.is_valid():
        form.save()
        return redirect('dashboard_farmacist')

    return render(request, 'Farmacist/farmacist_edit.html', {'form': form})



# 🟢 NOTIFICĂRI FARMACIST
@login_required
@farmacist_required
def notificari_farmacist(request):
    farmacist = request.user.farmacist
    notificari = NotificareFarmacist.objects.filter(farmacist=farmacist).order_by('-data')
    return render(request, 'Farmacist/farmacist_notificari.html', {'notificari': notificari})


# ---- API pentru preluare / închidere solicitare și chat ----
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from Client.models import SolicitareMesaj  # mesajele de chat

@login_required
@farmacist_required
@require_POST
def preia_solicitare(request):
    sid = request.POST.get('id') or request.POST.get('solicitare_id')
    if not sid:
        return JsonResponse({'ok': False, 'error': 'Missing id'}, status=400)
    farmacist = request.user.farmacist
    # incercăm să atribuim doar dacă nu există deja un preluat
    updated = SolicitareFarmacist.objects.filter(id=sid, preluat_de__isnull=True, rezolvat=False).update(preluat_de=farmacist)
    if updated:
        return JsonResponse({'ok': True})
    else:
        return JsonResponse({'ok': False, 'error': 'Solicitarea a fost preluată deja sau a fost închisă.'}, status=409)


@login_required
@farmacist_required
@require_POST
def inchide_solicitare(request):
    sid = request.POST.get('id')
    if not sid:
        return JsonResponse({'ok': False, 'error': 'Missing id'}, status=400)
    s = get_object_or_404(SolicitareFarmacist, id=sid)
    user = request.user

    # Permisiuni: poate închide farmacistul care a preluat SAU clientul proprietar
    is_farmacist = hasattr(user, 'farmacist') and s.preluat_de == user.farmacist
    is_client_owner = s.client.user == user
    if not (is_farmacist or is_client_owner):
        return JsonResponse({'ok': False, 'error': 'Nu aveți permisiunea de a închide această solicitare.'}, status=403)

    s.rezolvat = True
    s.save()
    return JsonResponse({'ok': True})


@login_required
def mesaje_solicitare(request, solicitare_id):
    s = get_object_or_404(SolicitareFarmacist, id=solicitare_id)
    # permisiune: clientul proprietar sau farmacistul preluat (permit vizualizare chiar dacă e închis)
    user = request.user
    is_farmacist_preluat = hasattr(user, 'farmacist') and s.preluat_de == user.farmacist
    is_client_owner = s.client.user == user
    if not (is_farmacist_preluat or is_client_owner):
        return JsonResponse({'ok': False, 'error': 'Acces interzis.'}, status=403)
    msgs = []
    for m in s.mesaje.order_by('data'):
        msgs.append({'id': m.id, 'sender': m.sender.username, 'mesaj': m.mesaj, 'data': m.data.strftime('%d.%m.%Y %H:%M:%S')})
    return JsonResponse({'ok': True, 'mesaje': msgs})


@login_required
@require_POST
def trimite_mesaj_solicitare(request):
    sid = request.POST.get('id') or request.POST.get('solicitare_id')
    text = request.POST.get('mesaj')
    if not sid or not text:
        return JsonResponse({'ok': False, 'error': 'Missing fields'}, status=400)
    s = get_object_or_404(SolicitareFarmacist, id=sid)
    user = request.user
    # permisiune: client proprietar sau farmacist (poate fi orice farmacist preluat sau nu)
    if not (s.client.user == user or (hasattr(user, 'farmacist') and (s.preluat_de is None or s.preluat_de == user.farmacist))):
        return JsonResponse({'ok': False, 'error': 'Acces interzis la trimis mesaje.'}, status=403)
    # Nu permitem trimiterea de mesaje dacă solicitarea este închisă
    if s.rezolvat:
        return JsonResponse({'ok': False, 'error': 'Solicitarea este închisă. Nu se pot trimite mesaje.'}, status=400)
    msg = SolicitareMesaj.objects.create(solicitare=s, sender=user, mesaj=text)
    return JsonResponse({'ok': True, 'mesaj': {'id': msg.id, 'sender': msg.sender.username, 'mesaj': msg.mesaj, 'data': msg.data.strftime('%d.%m.%Y %H:%M:%S')}})
