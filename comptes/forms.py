from django import forms

from config.listes import SPECIALITES

from .models import Utilisateur


class ProfilForm(forms.ModelForm):
    first_name = forms.CharField(label='Prénom', max_length=150)
    last_name = forms.CharField(label='Nom', max_length=150)
    specialite = forms.ChoiceField(
        label='Spécialité (facultatif)',
        choices=[('', 'Choisir')] + [(nom, nom) for nom in SPECIALITES],
        required=False,
    )

    class Meta:
        model = Utilisateur
        fields = ['last_name', 'first_name', 'specialite']


# CompteForm reprend le nom, le prénom et la spécialité de ProfilForm.
class CompteForm(ProfilForm):
    # « new-password » évite que le navigateur propose le mot de passe du responsable.
    password = forms.CharField(
        label='Mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    class Meta:
        model = Utilisateur
        fields = ['last_name', 'first_name', 'username', 'email', 'role', 'specialite', 'password']
        labels = {'email': 'E-mail'}
        help_texts = {'username': ''}
        error_messages = {
            'username': {'unique': "Ce nom d'utilisateur est déjà utilisé."},
        }

    def clean_email(self):
        email = self.cleaned_data['email']
        # « iexact » ignore les majuscules : Alice@... et alice@... sont la même adresse.
        if Utilisateur.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Cette adresse e-mail est déjà utilisée.')
        return email

    def save(self, commit=True):
        compte = super().save(commit=False)
        # set_password protège le mot de passe : il n'est jamais enregistré en clair.
        compte.set_password(self.cleaned_data['password'])
        if commit:
            compte.save()
        return compte
