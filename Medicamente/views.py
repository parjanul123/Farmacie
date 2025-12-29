from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Medicament, Magazin
from .forms import MedicamentForm, PharmacistMedicamentForm
from django.contrib.auth.decorators import user_passes_test
from datetime import date, timedelta

# profile-based check (avoid group dependency)
def este_farmacist(user):
    # Only allow access if user has a Farmacist profile and it's active
    if not user.is_authenticated:
        return False
    if not hasattr(user, 'farmacist'):
        return False
    return bool(getattr(user.farmacist, 'activ', False))

@login_required
@user_passes_test(este_farmacist)
def adauga_medicament(request):
    """Pharmacist-friendly add page: requires only nume, cantitate, pret."""
    if request.method == "POST":
        form = PharmacistMedicamentForm(request.POST)
        if form.is_valid():
            # decide magazin: try to match farmacist.magazin with existing Magazin or fallback
            magazin = Magazin.objects.first()
            if not magazin:
                magazin = Magazin.objects.create(nume='Farmacie implicită')

            medicament = form.save(commit=False)
            medicament.magazin = magazin
            # set reasonable defaults for required fields
            if not getattr(medicament, 'producator', None):
                medicament.producator = 'Necunoscut'
            if not getattr(medicament, 'data_expirarii', None):
                medicament.data_expirarii = date.today() + timedelta(days=365)
            medicament.disponibil = True
            medicament.save()
            # respect optional `next` parameter to return to dashboard
            next_url = request.POST.get('next') or request.GET.get('next') or None
            if next_url:
                return redirect(next_url)
            return redirect('medicamente:lista_medicamente')
    else:
        form = PharmacistMedicamentForm()
    return render(request, 'Medicamente/adauga_medicament.html', {'form': form})


@login_required
@user_passes_test(este_farmacist)
def editeaza_medicament(request, pk):
    medicament = get_object_or_404(Medicament, pk=pk)
    # use MedicamentForm which now includes `stoc` and `pret`
    form = MedicamentForm(request.POST or None, instance=medicament)
    if form.is_valid():
        form.save()
        return redirect('medicamente:lista_medicamente')
    return render(request, 'Medicamente/adauga_medicament.html', {'form': form, 'edit_mode': True})


@login_required
@user_passes_test(este_farmacist)
def adauga_stoc(request, pk):
    medicament = get_object_or_404(Medicament, pk=pk)
    if request.method == 'POST':
        try:
            delta = int(request.POST.get('cantitate', 0))
        except ValueError:
            delta = 0
        if delta > 0:
            medicament.stoc = medicament.stoc + delta
            medicament.save()
            # redirect back to `next` if provided (e.g., dashboard), else to list
            next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
            if next_url:
                return redirect(next_url)
            return redirect('medicamente:lista_medicamente')
    return render(request, 'Medicamente/adauga_stoc.html', {'medicament': medicament})


@login_required
@user_passes_test(este_farmacist)
def scade_stoc(request, pk):
    """Reduce stocul cu o cantitate trimisă (nu va scădea sub 0)."""
    medicament = get_object_or_404(Medicament, pk=pk)
    if request.method == 'POST':
        try:
            delta = int(request.POST.get('cantitate', 0))
        except ValueError:
            delta = 0
        if delta > 0:
            medicament.stoc = max(0, medicament.stoc - delta)
            medicament.save()
            next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
            if next_url:
                return redirect(next_url)
            return redirect('medicamente:lista_medicamente')
    return render(request, 'Medicamente/adauga_stoc.html', {'medicament': medicament, 'scade': True})


def sterge_medicament(request, pk):
    medicament = get_object_or_404(Medicament, pk=pk)
    if request.method == 'POST':
        medicament.delete()
        next_url = request.POST.get('next') or request.GET.get('next') or None
        if next_url:
            return redirect(next_url)
        return redirect('medicamente:lista_medicamente')
    return render(request, 'Medicamente/confirm_delete.html', {
        'object': medicament,
        'type': 'medicament',
        'cancel_url': 'medicamente:lista_medicamente'
    })


def lista_medicamente(request):
    # Optional filter by magazin (id passed as query param ?magazin=ID)
    magazin_id = request.GET.get('magazin')
    medicamente = Medicament.objects.filter(disponibil=True)
    magazin = None
    if magazin_id:
        try:
            magazin = Magazin.objects.get(id=magazin_id)
            medicamente = medicamente.filter(magazin=magazin)
        except Magazin.DoesNotExist:
            magazin = None
    return render(request, 'Medicamente/lista_medicamente.html', {
        'medicamente': medicamente,
        'magazin': magazin
    })