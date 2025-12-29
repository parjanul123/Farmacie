from django.shortcuts import render, redirect
from Farmacist.models import Farmacist
from Doctor.models import Doctor
from .forms import AdaugaFarmacistForm, AdaugaDoctorForm
from django.conf import settings


def dashboard_manager(request):
    # 🔐 acces permis doar în modul DEBUG
    if not settings.DEBUG:
        return render(request, "Manager/acces_refuzat.html", {
            "motiv": "Accesul direct la acest panou este permis doar în modul de dezvoltare (DEBUG=True)."
        })

    farmacisti = Farmacist.objects.all()
    doctori = Doctor.objects.all()
    return render(request, "Manager/manager_dashboard.html", {
        "farmacisti": farmacisti,
        "doctori": doctori
    })


def sterge_farmacist(request, pk):
    # acces permis doar în DEBUG ca restul panoului
    if not settings.DEBUG:
        return render(request, "Manager/acces_refuzat.html", {"motiv": "Acces restricționat."})

    farmacist = Farmacist.objects.filter(pk=pk).first()
    if not farmacist:
        return redirect('dashboard_manager')

    if request.method == 'POST':
        user = farmacist.user
        farmacist.delete()
        # delete user account too
        user.delete()
        return redirect('dashboard_manager')

    return render(request, 'Manager/confirm_delete.html', {
        'object': farmacist,
        'type': 'farmacist',
        'cancel_url': 'dashboard_manager'
    })


def sterge_doctor(request, pk):
    if not settings.DEBUG:
        return render(request, "Manager/acces_refuzat.html", {"motiv": "Acces restricționat."})

    doctor = Doctor.objects.filter(pk=pk).first()
    if not doctor:
        return redirect('dashboard_manager')

    if request.method == 'POST':
        user = doctor.user
        doctor.delete()
        user.delete()
        return redirect('dashboard_manager')

    return render(request, 'Manager/confirm_delete.html', {
        'object': doctor,
        'type': 'doctor',
        'cancel_url': 'dashboard_manager'
    })


def adauga_farmacist(request):
    if request.method == "POST":
        form = AdaugaFarmacistForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard_manager")
    else:
        form = AdaugaFarmacistForm()
    return render(request, "Manager/adauga_farmacist.html", {"form": form})


def adauga_doctor(request):
    if request.method == "POST":
        form = AdaugaDoctorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard_manager")
    else:
        form = AdaugaDoctorForm()
    return render(request, "Manager/adauga_doctor.html", {"form": form})
