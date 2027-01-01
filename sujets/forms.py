from django import forms

from config.listes import DOMAINES, SPECIALITES

from .models import Sujet


class SujetForm(forms.ModelForm):
    specialite = forms.ChoiceField(
        label='Spécialité',
        choices=[('', 'Choisir')] + [(nom, nom) for nom in SPECIALITES],
    )

    # Tous les domaines, groupés par spécialité. La page n'affiche que ceux de la spécialité choisie.
    domaine = forms.ChoiceField(
        label='Domaine',
        choices=[('', 'Choisir')] + [
            (specialite, [(nom, nom) for nom in domaines])
            for specialite, domaines in DOMAINES.items()
        ],
    )

    class Meta:
        model = Sujet
        # L'état et l'enseignant sont remplis par l'application, pas par le formulaire.
        fields = ['titre', 'description', 'specialite', 'domaine']

    def __init__(self, *args, enseignant, **kwargs):
        super().__init__(*args, **kwargs)
        # Si le compte a déjà une spécialité, elle est affichée et ne peut pas être changée.
        # « disabled » : Django ignore aussi toute autre valeur envoyée par le navigateur.
        if enseignant.specialite in DOMAINES:
            self.fields['specialite'].initial = enseignant.specialite
            self.fields['specialite'].disabled = True

    def clean(self):
        donnees = super().clean()
        specialite = donnees.get('specialite')
        domaine = donnees.get('domaine')
        # Vérification côté serveur : le domaine doit appartenir à la spécialité.
        if specialite and domaine and domaine not in DOMAINES[specialite]:
            self.add_error('domaine', "Ce domaine n'appartient pas à la spécialité choisie.")
        return donnees
