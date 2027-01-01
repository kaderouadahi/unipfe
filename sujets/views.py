from django.shortcuts import redirect, render

from comptes.decorators import role_requis
from comptes.models import Utilisateur

from .forms import SujetForm
from .models import Sujet


@role_requis(Utilisateur.Role.RESPONSABLE)
def a_valider(request):
    return render(request, 'sujets/a_valider.html')


@role_requis(Utilisateur.Role.ENSEIGNANT)
def mes_sujets(request):
    sujets = Sujet.objects.filter(enseignant=request.user).order_by('-date_depot')
    return render(request, 'sujets/mes_sujets.html', {'sujets': sujets})


@role_requis(Utilisateur.Role.ENSEIGNANT)
def deposer(request):
    form = SujetForm(request.POST or None, enseignant=request.user)
    if form.is_valid():
        sujet = form.save(commit=False)
        sujet.enseignant = request.user
        sujet.save()
        return redirect('mes_sujets')
    return render(request, 'sujets/deposer.html', {'form': form})
