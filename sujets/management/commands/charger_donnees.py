from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand
from django.utils.crypto import get_random_string

from comptes.models import Utilisateur
from sujets.models import Sujet

Role = Utilisateur.Role
Etat = Sujet.Etat

# Toutes les personnes sont inventées.
# Nom d'utilisateur, prénom, nom, rôle, spécialité.
COMPTES = [
    ('demo.responsable', 'Samir', 'Exemple', Role.RESPONSABLE, ''),
    ('demo.enseignant1', 'Karim', 'Exemple', Role.ENSEIGNANT, 'Génie logiciel'),
    ('demo.enseignant2', 'Nadia', 'Fictif', Role.ENSEIGNANT, ''),
    ('demo.etudiant1', 'Alice', 'Exemple', Role.ETUDIANT, 'Génie logiciel'),
    ('demo.etudiant2', 'Yacine', 'Fictif', Role.ETUDIANT, 'Génie civil'),
]

# Titre, description, spécialité, domaine, enseignant, état, motif du rejet.
SUJETS = [
    (
        'Prise de rendez-vous pour une clinique',
        "Une application web où un patient réserve, déplace ou annule un rendez-vous.",
        'Génie logiciel', 'Santé', 'demo.enseignant1', Etat.VALIDE, '',
    ),
    (
        'Assistant de révision pour étudiants',
        "Un outil qui propose des questions de révision à partir d'un cours.",
        'Génie logiciel', 'Intelligence artificielle', 'demo.enseignant1', Etat.VALIDE, '',
    ),
    (
        "Suivi de l'énergie d'un bâtiment",
        "Mesurer la consommation d'un bâtiment et proposer des travaux pour la réduire.",
        'Génie civil', 'Énergie', 'demo.enseignant2', Etat.VALIDE, '',
    ),
    (
        'Covoiturage entre étudiants',
        "Un site où les étudiants proposent et trouvent des trajets vers l'université.",
        'Génie logiciel', 'Développement web', 'demo.enseignant1', Etat.EN_ATTENTE, '',
    ),
    (
        'Arrosage économe en eau',
        "Comparer plusieurs rythmes d'arrosage et leur effet sur la croissance des plantes.",
        'Biologie', 'Agriculture', 'demo.enseignant2', Etat.EN_ATTENTE, '',
    ),
    (
        'Coffre-fort de mots de passe',
        "Une application pour ranger ses mots de passe.",
        'Génie logiciel', 'Cybersécurité', 'demo.enseignant1', Etat.REJETE,
        'La description est trop courte. Précisez les fonctionnalités attendues.',
    ),
]


class Command(BaseCommand):
    help = 'Charge les comptes et les sujets fictifs. Peut être relancée sans créer de doublon.'

    def handle(self, *args, **options):
        # Le dépôt est public : le mot de passe est tiré au hasard, jamais écrit dans le code.
        mot_de_passe = get_random_string(12)

        for username, prenom, nom, role, specialite in COMPTES:
            Utilisateur.objects.update_or_create(username=username, defaults={
                'first_name': prenom,
                'last_name': nom,
                'email': f'{username}@exemple.test',
                'role': role,
                'specialite': specialite,
                'password': make_password(mot_de_passe),
            })

        for titre, description, specialite, domaine, enseignant, etat, motif in SUJETS:
            Sujet.objects.update_or_create(
                titre=titre,
                enseignant=Utilisateur.objects.get(username=enseignant),
                defaults={
                    'description': description,
                    'specialite': specialite,
                    'domaine': domaine,
                    'etat': etat,
                    'motif_rejet': motif,
                },
            )

        lignes = [f'{username} ({role.label})' for username, _, _, role, _ in COMPTES]
        lignes.append(f'Mot de passe commun : {mot_de_passe}')
        identifiants = '\n'.join(lignes)

        # Ce fichier reste sur l'ordinateur : il est dans le .gitignore.
        fichier = settings.BASE_DIR / 'comptes_fictifs.txt'
        fichier.write_text(identifiants + '\n', encoding='utf-8')

        self.stdout.write(f'{len(COMPTES)} comptes et {len(SUJETS)} sujets fictifs sont prêts.')
        self.stdout.write(identifiants)
        self.stdout.write(f'Ces identifiants sont aussi dans {fichier.name}.')
