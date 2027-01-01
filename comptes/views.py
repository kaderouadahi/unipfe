from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .decorators import role_requis
from .forms import CompteForm, ProfilForm
from .models import Utilisateur


@login_required
def accueil(request):
    return render(request, 'comptes/accueil.html')


@login_required
def profil(request):
    # Toujours la personne connectée : personne ne peut ouvrir le profil d'un autre.
    form = ProfilForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, 'Vos modifications sont enregistrées.')
        return redirect('profil')

    return render(request, 'comptes/profil.html', {'form': form})


@role_requis(Utilisateur.Role.RESPONSABLE)
def comptes(request):
    form = CompteForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('comptes')

    liste = Utilisateur.objects.order_by('last_name', 'first_name')
    return render(request, 'comptes/comptes.html', {'form': form, 'comptes': liste})
