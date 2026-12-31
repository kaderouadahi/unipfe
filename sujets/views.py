from django.shortcuts import render

from comptes.decorators import role_requis
from comptes.models import Utilisateur


@role_requis(Utilisateur.Role.RESPONSABLE)
def a_valider(request):
    return render(request, 'sujets/a_valider.html')
