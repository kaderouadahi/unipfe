from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render

from .forms import CompteForm
from .models import Utilisateur


@login_required
def accueil(request):
    return render(request, 'comptes/accueil.html')


@login_required
def comptes(request):
    # Contrôle provisoire : UP-11 le remplacera par la règle commune.
    if request.user.role != Utilisateur.Role.RESPONSABLE:
        return HttpResponseForbidden('Accès refusé')

    form = CompteForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('comptes')

    liste = Utilisateur.objects.order_by('last_name', 'first_name')
    return render(request, 'comptes/comptes.html', {'form': form, 'comptes': liste})
