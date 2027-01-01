import re
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase

from comptes.models import Utilisateur
from config.listes import DOMAINES

from .models import Sujet


class ChargerDonneesTests(TestCase):
    def setUp(self):
        # Les tests écrivent dans un dossier temporaire, pas dans le vrai comptes_fictifs.txt.
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        reglage = self.settings(BASE_DIR=Path(dossier.name))
        reglage.enable()
        self.addCleanup(reglage.disable)
        self.fichier = Path(dossier.name) / 'comptes_fictifs.txt'

    def charger(self):
        """Lance la commande et renvoie le mot de passe affiché."""
        sortie = StringIO()
        call_command('charger_donnees', stdout=sortie)
        return re.search(r'Mot de passe commun : (\S+)', sortie.getvalue()).group(1)

    def test_il_y_a_un_compte_par_role_qui_peut_se_connecter(self):
        mot_de_passe = self.charger()
        for role in Utilisateur.Role.values:
            with self.subTest(role=role):
                compte = Utilisateur.objects.filter(role=role).first()
                self.assertTrue(self.client.login(username=compte.username, password=mot_de_passe))

    def test_le_fichier_local_contient_les_identifiants_du_dernier_lancement(self):
        self.charger()
        mot_de_passe = self.charger()
        contenu = self.fichier.read_text(encoding='utf-8')
        self.assertIn(f'Mot de passe commun : {mot_de_passe}', contenu)
        self.assertEqual(contenu.count('Mot de passe commun'), 1)
        for compte in Utilisateur.objects.all():
            self.assertIn(compte.username, contenu)

    def test_il_y_a_des_sujets_dans_chaque_etat(self):
        self.charger()
        for etat in Sujet.Etat.values:
            with self.subTest(etat=etat):
                self.assertTrue(Sujet.objects.filter(etat=etat).exists())

    def test_seuls_les_sujets_rejetes_ont_un_motif(self):
        self.charger()
        for sujet in Sujet.objects.all():
            with self.subTest(sujet=sujet.titre):
                self.assertEqual(bool(sujet.motif_rejet), sujet.etat == Sujet.Etat.REJETE)

    def test_les_sujets_respectent_les_regles_de_depot(self):
        self.charger()
        for sujet in Sujet.objects.select_related('enseignant'):
            with self.subTest(sujet=sujet.titre):
                self.assertIn(sujet.domaine, DOMAINES[sujet.specialite])
                self.assertEqual(sujet.enseignant.role, Utilisateur.Role.ENSEIGNANT)
                # Un enseignant qui a une spécialité dépose seulement dans celle-ci.
                self.assertIn(sujet.enseignant.specialite, ('', sujet.specialite))

    def test_relancer_remet_les_exemples_a_zero_sans_doublon(self):
        self.charger()
        nombres = Utilisateur.objects.count(), Sujet.objects.count()
        sujet = Sujet.objects.filter(etat=Sujet.Etat.EN_ATTENTE).first()
        sujet.etat = Sujet.Etat.REJETE
        sujet.motif_rejet = 'Essai'
        sujet.save()

        mot_de_passe = self.charger()

        self.assertEqual((Utilisateur.objects.count(), Sujet.objects.count()), nombres)
        sujet.refresh_from_db()
        self.assertEqual((sujet.etat, sujet.motif_rejet), (Sujet.Etat.EN_ATTENTE, ''))
        self.assertTrue(self.client.login(username='demo.etudiant1', password=mot_de_passe))

    def test_les_autres_comptes_et_sujets_ne_changent_pas(self):
        compte = Utilisateur.objects.create_user(
            username='responsable', password='mot-de-passe-fictif',
            email='responsable@exemple.test', role=Utilisateur.Role.RESPONSABLE,
        )
        enseignant = Utilisateur.objects.create_user(
            username='autre', password='mot-de-passe-fictif',
            email='autre@exemple.test', role=Utilisateur.Role.ENSEIGNANT,
        )
        sujet = Sujet.objects.create(
            titre='Covoiturage entre étudiants', description='À garder', specialite='Chimie',
            domaine='Santé', enseignant=enseignant,
        )

        self.charger()

        compte.refresh_from_db()
        sujet.refresh_from_db()
        self.assertTrue(compte.check_password('mot-de-passe-fictif'))
        self.assertEqual((sujet.description, sujet.enseignant), ('À garder', enseignant))
