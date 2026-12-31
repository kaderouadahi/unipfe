from django.test import TestCase
from django.urls import reverse

from comptes.models import Utilisateur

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
