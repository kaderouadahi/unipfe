from django import forms

from config.listes import SPECIALITES

from .models import Sujet


class SujetForm(forms.ModelForm):
    specialite = forms.ChoiceField(
        label='Spécialité',
        choices=[('', 'Choisir')] + [(nom, nom) for nom in SPECIALITES],
    )

    class Meta:
        model = Sujet
        # L'état et l'enseignant sont remplis par l'application, pas par le formulaire.
        fields = ['titre', 'description', 'specialite', 'domaine']
