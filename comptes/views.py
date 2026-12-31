from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .decorators import role_requis
from .forms import CompteForm
from .models import Utilisateur


@login_required
def accueil(request):
    return render(request, 'comptes/accueil.html')


@role_requis(Utilisateur.Role.RESPONSABLE)
def comptes(request):
    form = CompteForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('comptes')

    liste = Utilisateur.objects.order_by('last_name', 'first_name')
    return render(request, 'comptes/comptes.html', {'form': form, 'comptes': liste})
