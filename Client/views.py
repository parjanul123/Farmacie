from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.urls import reverse
from Medicamente.models import Medicament, Magazin
from Doctor.models import Reteta, RetetaTrimisa
from Farmacist.models import Farmacist
from Doctor.models import NotificareFarmacist
from .models import Client, Comanda, SolicitareFarmacist
from .forms import RegisterForm, SolicitareFarmacistForm


# 🧾 Înregistrare client
def register_client(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            # RegisterForm.save() now creates a User and returns it
            user = form.save()
            Client.objects.create(user=user)
            # redirect to login and show generated username via query params
            login_url = reverse('login_client') + f"?created=1&username={user.username}"
            return redirect(login_url)
        else:
            # Form invalid — re-render with the form so errors are visible and inputs are preserved
            return render(request, 'Client/client_register.html', {'form': form})
    else:
        form = RegisterForm()
    return render(request, 'Client/client_register.html', {'form': form})


# 🔐 Login client

def login_client(request):
    # Show a friendly message after registration if provided via query params
    created_username = request.GET.get('username')
    created = request.GET.get('created')

    if request.method == "POST":
        identifier = request.POST.get('username')  # may be username or email
        parola = request.POST.get('password')

        # First try direct username auth
        user = authenticate(username=identifier, password=parola)
        if user is None:
            # Try email lookup
            try:
                user_obj = User.objects.get(email=identifier)
                user = authenticate(username=user_obj.username, password=parola)
            except User.DoesNotExist:
                user = None

        if user:
            login(request, user)
            return redirect('dashboard_client')
        else:
            return render(request, 'Client/client_login.html', {'error': '❌ Date invalide.'})

    context = {}
    if created and created_username:
        context['success'] = f"✅ Cont creat. Username generat: {created_username} (poți folosi și emailul)."

    return render(request, 'Client/client_login.html', context)


# 🏠 Dashboard client
@login_required

def dashboard_client(request):
    # If the logged-in user doesn't yet have a Client profile, create a minimal one.
    client, created = Client.objects.get_or_create(user=request.user, defaults={'adresa': '', 'telefon': ''})
    if created:
        # Optionally: you could redirect to a profile completion page instead
        # For now we silently create the profile so the dashboard works immediately.
        pass

    retete_primite = RetetaTrimisa.objects.filter(client=client)
    # Show only placed orders (exclude items that are still in the cart)
    comenzi = Comanda.objects.filter(client=client).exclude(status='În coș')

    magazin_principal = Magazin.objects.first()

    # Cart items (status == 'În coș')
    cos_items = Comanda.objects.filter(client=client, status='În coș')
    cart_count = cos_items.count()

    # solicitări client (inclusiv cele active)
    solicitari = SolicitareFarmacist.objects.filter(client=client).order_by('-data')

    return render(request, 'Client/dashboard_client.html', {
        'client': client,
        'retete': retete_primite,
        'comenzi': comenzi,
        'magazin_principal': magazin_principal,
        'cart_count': cart_count,
        'solicitari': solicitari
    })


# 💊 Cumpără medicament
@login_required
def cumpara_medicament(request, medicament_id):
    # Ensure client profile exists
    client, _ = Client.objects.get_or_create(user=request.user, defaults={'adresa': '', 'telefon': ''})
    medicament = Medicament.objects.get(id=medicament_id)
    Comanda.objects.create(client=client, medicament=medicament)

    # scade stocul
    medicament.stoc = max(0, medicament.stoc - 1)
    medicament.save()

    return redirect('dashboard_client')


# 🆘 Solicită ajutor farmacist
@login_required
def solicita_farmacist(request):
    # Ensure client profile exists (avoid DoesNotExist when user somehow lacks a Client)
    client, _ = Client.objects.get_or_create(user=request.user, defaults={'adresa': '', 'telefon': ''})

    # block new solicitare if there's an open one
    if SolicitareFarmacist.objects.filter(client=client, rezolvat=False).exists():
        return render(request, 'Client/solicita_farmacist.html', {
            'form': SolicitareFarmacistForm(),
            'error': 'Aveți deja o solicitare deschisă. Așteptați până este închisă înainte de a crea alta.'
        })

    if request.method == "POST":
        form = SolicitareFarmacistForm(request.POST)
        if form.is_valid():
            solicitare = form.save(commit=False)
            solicitare.client = client
            solicitare.save()

            # notifică farmacistul
            for f in Farmacist.objects.all():
                NotificareFarmacist.objects.create(
                    farmacist=f,
                    mesaj=f"🆘 Solicitare nouă de la {client.user.username}: {solicitare.mesaj}"
                )

            return redirect('dashboard_client')
    else:
        form = SolicitareFarmacistForm()
    return render(request, 'Client/solicita_farmacist.html', {'form': form})


# 🧺 Coș client - adaugă produs în coș (nu scade stoc)
@login_required
def adauga_in_cos(request, medicament_id):
    client, _ = Client.objects.get_or_create(user=request.user, defaults={'adresa': '', 'telefon': ''})
    medicament = Medicament.objects.get(id=medicament_id)
    # Dacă există deja în coș, incrementează cantitatea
    com = Comanda.objects.filter(client=client, medicament=medicament, status='În coș').first()
    if com:
        com.cantitate = com.cantitate + 1
        com.save()
    else:
        Comanda.objects.create(client=client, medicament=medicament, cantitate=1, status='În coș')
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or reverse('medicamente:lista_medicamente')
    return redirect(next_url)


# 🛒 Vizualizează coș
@login_required
def cos_client(request):
    client = Client.objects.get(user=request.user)
    cos_items = Comanda.objects.filter(client=client, status='În coș')
    return render(request, 'Client/cart.html', {'cos': cos_items})


# ✅ Finalizează comanda: verifică stoc și marchează comenzile din coș ca 'În procesare' sau 'Lipsă'
@login_required
def finalizeaza_cos(request):
    client = Client.objects.get(user=request.user)
    cos_items = Comanda.objects.filter(client=client, status='În coș')
    for c in cos_items:
        med = c.medicament
        if med.stoc >= c.cantitate:
            med.stoc = max(0, med.stoc - c.cantitate)
            med.save()
            c.status = 'În procesare'
            c.save()
        else:
            c.status = 'Lipsă'
            c.save()
            for f in Farmacist.objects.all():
                NotificareFarmacist.objects.create(
                    farmacist=f,
                    mesaj=f"⚠️ Comandă pentru '{med.nume}' a fost plasată dar nu este în stoc (client: {client.user.username})."
                )
    return redirect('dashboard_client')


# 🗑️ Șterge un item din coș
@login_required
def sterge_din_cos(request, comanda_id):
    com = get_object_or_404(Comanda, id=comanda_id, client__user=request.user, status='În coș')
    if request.method == 'POST':
        com.delete()
        return redirect('cos_client')
    return render(request, 'Client/confirm_delete.html', {'object': com, 'type': 'comandă', 'cancel_url': 'cos_client'})


# ---------- API endpoints for cart (AJAX) ----------
@login_required
def cos_json(request):
    client = Client.objects.get(user=request.user)
    cos_items = Comanda.objects.filter(client=client, status='În coș')
    results = []
    for c in cos_items:
        results.append({
            'id': c.id,
            'medicament_id': c.medicament.id,
            'nume': c.medicament.nume,
            'cantitate': c.cantitate,
            'pret': str(c.medicament.pret)
        })
    return JsonResponse({'results': results, 'count': cos_items.count()})


@login_required
def adauga_in_cos_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST allowed'}, status=405)
    client, _ = Client.objects.get_or_create(user=request.user, defaults={'adresa': '', 'telefon': ''})
    mid = request.POST.get('medicament_id') or request.POST.get('medicament')
    if not mid:
        return JsonResponse({'error': 'Missing medicament id'}, status=400)
    medicament = Medicament.objects.get(id=mid)
    com = Comanda.objects.filter(client=client, medicament=medicament, status='În coș').first()
    if com:
        com.cantitate += 1
        com.save()
    else:
        com = Comanda.objects.create(client=client, medicament=medicament, cantitate=1, status='În coș')
    return JsonResponse({'ok': True, 'count': Comanda.objects.filter(client=client, status='În coș').count()})
