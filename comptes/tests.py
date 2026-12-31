from django.test import TestCase
from django.urls import reverse

from .models import Utilisateur

MOT_DE_PASSE = 'mot-de-passe-fictif'
MESSAGE_ERREUR = "Nom d'utilisateur ou mot de passe incorrect."


class ConnexionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.utilisateur = Utilisateur.objects.create_user(
            username='amina',
            password=MOT_DE_PASSE,
            email='amina@exemple.test',
            first_name='Amina',
            last_name='Fictive',
            role=Utilisateur.Role.ETUDIANT,
        )

    def test_connexion_valide_par_nom_utilisateur_ouvre_accueil(self):
        reponse = self.client.post(
            reverse('connexion'),
            {'username': 'amina', 'password': MOT_DE_PASSE},
            follow=True,
        )
        self.assertRedirects(reponse, reverse('accueil'))
        self.assertContains(reponse, 'Amina Fictive')
        self.assertContains(reponse, 'Étudiant')

    def test_mauvais_mot_de_passe_affiche_un_message_et_ne_connecte_pas(self):
        reponse = self.client.post(
            reverse('connexion'),
            {'username': 'amina', 'password': 'faux'},
        )
        self.assertContains(reponse, MESSAGE_ERREUR)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_apres_deconnexion_accueil_redirige_vers_connexion(self):
        self.client.force_login(self.utilisateur)
        reponse = self.client.post(reverse('deconnexion'))
        self.assertRedirects(reponse, reverse('connexion'))
        reponse = self.client.get(reverse('accueil'))
        self.assertRedirects(reponse, f"{reverse('connexion')}?next={reverse('accueil')}")

    def test_accueil_sans_connexion_redirige_vers_connexion(self):
        reponse = self.client.get(reverse('accueil'))
        self.assertRedirects(reponse, f"{reverse('connexion')}?next={reverse('accueil')}")
