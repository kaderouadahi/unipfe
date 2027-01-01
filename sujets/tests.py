from django.test import TestCase
from django.urls import reverse

from comptes.models import Utilisateur

from .models import Sujet

ADRESSE = '/sujets/a-valider/'


class ValidationAccesTests(TestCase):
    def connecter(self, role):
        self.client.force_login(Utilisateur.objects.create_user(
            username=role,
            password='mot-de-passe-fictif',
            email=f'{role}@exemple.test',
            role=role,
        ))

    def test_etudiant_est_refuse(self):
        self.connecter(Utilisateur.Role.ETUDIANT)
        reponse = self.client.get(ADRESSE)
        self.assertContains(reponse, 'Accès refusé', status_code=403)

    def test_enseignant_est_refuse(self):
        self.connecter(Utilisateur.Role.ENSEIGNANT)
        self.assertEqual(self.client.get(ADRESSE).status_code, 403)

    def test_responsable_ouvre_la_page(self):
        self.connecter(Utilisateur.Role.RESPONSABLE)
        self.assertContains(self.client.get(ADRESSE), 'Sujets à valider')

    def test_sans_connexion_redirige_vers_connexion(self):
        reponse = self.client.get(ADRESSE)
        self.assertRedirects(reponse, f"{reverse('connexion')}?next={ADRESSE}")


class DepotTests(TestCase):
    donnees = {
        'titre': 'Sujet fictif',
        'description': 'Description fictive',
        'specialite': 'Génie logiciel',
        'domaine': 'Développement web',
    }

    def connecter(self, role):
        utilisateur = Utilisateur.objects.create_user(
            username=role,
            password='mot-de-passe-fictif',
            email=f'{role}@exemple.test',
            role=role,
        )
        self.client.force_login(utilisateur)
        return utilisateur

    def test_depot_enregistre_un_sujet_en_attente(self):
        enseignant = self.connecter(Utilisateur.Role.ENSEIGNANT)
        reponse = self.client.post(reverse('deposer_sujet'), self.donnees)
        self.assertRedirects(reponse, reverse('mes_sujets'))
        sujet = Sujet.objects.get()
        self.assertEqual(sujet.enseignant, enseignant)
        self.assertEqual(sujet.etat, Sujet.Etat.EN_ATTENTE)

    def test_titre_obligatoire(self):
        self.connecter(Utilisateur.Role.ENSEIGNANT)
        self.client.post(reverse('deposer_sujet'), {**self.donnees, 'titre': ''})
        self.assertFalse(Sujet.objects.exists())

    def test_etudiant_ne_peut_pas_deposer(self):
        self.connecter(Utilisateur.Role.ETUDIANT)
        reponse = self.client.post(reverse('deposer_sujet'), self.donnees)
        self.assertEqual(reponse.status_code, 403)
        self.assertFalse(Sujet.objects.exists())

    def test_domaine_d_une_autre_specialite_est_refuse(self):
        self.connecter(Utilisateur.Role.ENSEIGNANT)
        reponse = self.client.post(reverse('deposer_sujet'), {**self.donnees, 'domaine': 'Agriculture'})
        self.assertContains(reponse, 'appartient pas')
        self.assertFalse(Sujet.objects.exists())

    def test_specialite_du_compte_ne_peut_pas_etre_changee(self):
        enseignant = self.connecter(Utilisateur.Role.ENSEIGNANT)
        enseignant.specialite = 'Chimie'
        enseignant.save()
        # Le navigateur envoie une autre spécialité : elle doit être ignorée.
        self.client.post(reverse('deposer_sujet'), {**self.donnees, 'domaine': 'Agriculture'})
        self.assertEqual(Sujet.objects.get().specialite, 'Chimie')


class DecisionTests(TestCase):
    def setUp(self):
        enseignant, responsable = [
            Utilisateur.objects.create_user(
                username=role,
                password='mot-de-passe-fictif',
                email=f'{role}@exemple.test',
                role=role,
            )
            for role in (Utilisateur.Role.ENSEIGNANT, Utilisateur.Role.RESPONSABLE)
        ]
        self.enseignant = enseignant
        self.sujet = Sujet.objects.create(
            titre='Sujet fictif', description='Description', specialite='Chimie',
            domaine='Santé', enseignant=enseignant,
        )
        self.client.force_login(responsable)
        self.adresse = reverse('decider_sujet', args=[self.sujet.id])

    def decider(self, **donnees):
        reponse = self.client.post(self.adresse, donnees)
        self.sujet.refresh_from_db()
        return reponse

    def test_valider(self):
        self.decider(decision='valider')
        self.assertEqual(self.sujet.etat, Sujet.Etat.VALIDE)

    def test_rejeter_avec_motif(self):
        self.decider(decision='rejeter', motif='Trop vague')
        self.assertEqual(self.sujet.etat, Sujet.Etat.REJETE)
        self.assertEqual(self.sujet.motif_rejet, 'Trop vague')

    def test_rejeter_sans_motif_est_refuse(self):
        self.decider(decision='rejeter', motif='   ')
        self.assertEqual(self.sujet.etat, Sujet.Etat.EN_ATTENTE)

    def test_enseignant_ne_peut_pas_decider(self):
        self.client.force_login(self.enseignant)
        self.assertEqual(self.decider(decision='valider').status_code, 403)
        self.assertEqual(self.sujet.etat, Sujet.Etat.EN_ATTENTE)


class ModificationTests(TestCase):
    def setUp(self):
        self.enseignant = Utilisateur.objects.create_user(
            username='prof', password='mot-de-passe-fictif', email='prof@exemple.test',
            role=Utilisateur.Role.ENSEIGNANT,
        )
        self.client.force_login(self.enseignant)

    def modifier(self, etat, auteur=None):
        sujet = Sujet.objects.create(
            titre='Ancien titre', description='Description', specialite='Chimie',
            domaine='Santé', etat=etat, motif_rejet='', enseignant=auteur or self.enseignant,
        )
        reponse = self.client.post(reverse('modifier_sujet', args=[sujet.id]), {
            'titre': 'Nouveau titre', 'description': 'Description',
            'specialite': 'Chimie', 'domaine': 'Santé',
        })
        sujet.refresh_from_db()
        return reponse, sujet

    def test_modifier_un_sujet_en_attente(self):
        reponse, sujet = self.modifier(Sujet.Etat.EN_ATTENTE)
        self.assertRedirects(reponse, reverse('mes_sujets'))
        self.assertEqual(sujet.titre, 'Nouveau titre')

    def test_un_sujet_rejete_repasse_en_attente(self):
        _, sujet = self.modifier(Sujet.Etat.REJETE)
        self.assertEqual(sujet.etat, Sujet.Etat.EN_ATTENTE)

    def test_un_sujet_valide_ne_se_modifie_pas(self):
        reponse, sujet = self.modifier(Sujet.Etat.VALIDE)
        self.assertEqual(reponse.status_code, 404)
        self.assertEqual(sujet.titre, 'Ancien titre')

    def test_le_sujet_d_un_autre_ne_se_modifie_pas(self):
        autre = Utilisateur.objects.create_user(
            username='autre', password='mot-de-passe-fictif', email='autre@exemple.test',
            role=Utilisateur.Role.ENSEIGNANT,
        )
        reponse, sujet = self.modifier(Sujet.Etat.EN_ATTENTE, autre)
        self.assertEqual(reponse.status_code, 404)
        self.assertEqual(sujet.titre, 'Ancien titre')
