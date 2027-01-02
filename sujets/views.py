import unicodedata
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from comptes.decorators import role_requis
from comptes.models import Utilisateur

from .forms import SujetForm
from .models import Sujet


@role_requis(Utilisateur.Role.RESPONSABLE)
def a_valider(request):
    sujets = (Sujet.objects.filter(etat=Sujet.Etat.EN_ATTENTE)
            .select_related('enseignant').order_by('date_depot'))
    return render(request, 'sujets/a_valider.html', {'sujets': sujets})


@role_requis(Utilisateur.Role.RESPONSABLE)
@require_POST
def decider(request, sujet_id):
    # Seul un sujet encore en attente peut être validé ou rejeté.
    sujet = get_object_or_404(Sujet, pk=sujet_id, etat=Sujet.Etat.EN_ATTENTE)
    decision = request.POST.get('decision')
    motif = request.POST.get('motif', '').strip()
    if decision == 'valider':
        sujet.etat = Sujet.Etat.VALIDE
        sujet.save()
        messages.success(request, f'Sujet « {sujet.titre} » validé.')
    elif decision == 'rejeter' and motif:
        sujet.etat = Sujet.Etat.REJETE
        sujet.motif_rejet = motif
        sujet.save()
        messages.success(request, f'Sujet « {sujet.titre} » rejeté.')
    else:
        messages.error(request, 'Pour rejeter un sujet, écrivez le motif du rejet.')
    return redirect('sujets_a_valider')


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


@role_requis(Utilisateur.Role.ENSEIGNANT)
def modifier(request, sujet_id):
    # Un enseignant ne modifie que ses propres sujets, et pas ceux déjà validés.
    sujet = get_object_or_404(
        Sujet, pk=sujet_id, enseignant=request.user,
        etat__in=[Sujet.Etat.EN_ATTENTE, Sujet.Etat.REJETE],
    )
    form = SujetForm(request.POST or None, instance=sujet, enseignant=request.user)
    if form.is_valid():
        sujet = form.save(commit=False)
        # Un sujet corrigé repart en validation.
        sujet.etat = Sujet.Etat.EN_ATTENTE
        sujet.motif_rejet = ''
        sujet.save()
        return redirect('mes_sujets')
    return render(request, 'sujets/deposer.html', {'form': form, 'sujet': sujet})


def sans_accents(texte):
    decompose = unicodedata.normalize('NFD', texte)
    return ''.join(c for c in decompose if not unicodedata.combining(c)).casefold()
@login_required
def catalogue(request):
    valides = Sujet.objects.filter(etat=Sujet.Etat.VALIDE)
    q = request.GET.get('q', '').strip()
    specialite = request.GET.get('specialite', '')
    domaine = request.GET.get('domaine', '')
    encadrant = request.GET.get('encadrant', '')

    sujets = valides.select_related('enseignant').order_by('titre')
    if specialite:
        sujets = sujets.filter(specialite=specialite)
    if domaine:
        sujets = sujets.filter(domaine=domaine)
    if encadrant.isdigit():
        sujets = sujets.filter(enseignant_id=encadrant)
    if q:
        recherche = sans_accents(q)
        sujets = [s for s in sujets if recherche in sans_accents(s.titre)]
    return render(request, 'sujets/catalogue.html', {
        'sujets': sujets,
        'q': q,
        'specialite': specialite,
        'domaine': domaine,
        'encadrant': encadrant,
        'specialites': valides.values_list('specialite', flat=True).order_by('specialite').distinct(),
        'domaines': valides.values_list('domaine', flat=True).order_by('domaine').distinct(),
        'encadrants': Utilisateur.objects.filter(sujet__etat=Sujet.Etat.VALIDE).order_by('last_name').distinct(),
    })


@login_required
def fiche(request, sujet_id):
    sujet = (Sujet.objects.select_related('enseignant')
            .filter(pk=sujet_id, etat=Sujet.Etat.VALIDE).first())
    if sujet is None:
        return render(request, 'sujets/fiche_introuvable.html', status=404)
    return render(request, 'sujets/fiche.html', {'sujet': sujet})