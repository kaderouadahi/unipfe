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


class ComptesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.responsable = cls.creer('responsable', Utilisateur.Role.RESPONSABLE)
        cls.enseignant = cls.creer('karim', Utilisateur.Role.ENSEIGNANT)
        cls.etudiant = cls.creer('amina', Utilisateur.Role.ETUDIANT)

    @staticmethod
    def creer(nom_utilisateur, role):
        return Utilisateur.objects.create_user(
            username=nom_utilisateur,
            password=MOT_DE_PASSE,
            email=f'{nom_utilisateur}@exemple.test',
            first_name=nom_utilisateur.capitalize(),
            last_name='Fictif',
            role=role,
        )

    def envoyer(self, **changements):
        donnees = {
            'last_name': 'Exemple',
            'first_name': 'Alice',
            'username': 'alice.exemple',
            'email': 'alice@exemple.test',
            'role': 'etudiant',
            'specialite': 'Génie logiciel',
            'password': MOT_DE_PASSE,
        }
        donnees.update(changements)
        self.client.force_login(self.responsable)
        return self.client.post(reverse('comptes'), donnees)

    def test_responsable_cree_un_compte_visible_dans_la_liste(self):
        reponse = self.envoyer()
        self.assertRedirects(reponse, reverse('comptes'))
        compte = Utilisateur.objects.get(username='alice.exemple')
        self.assertEqual(compte.get_full_name(), 'Alice Exemple')
        self.assertEqual(compte.role, Utilisateur.Role.ETUDIANT)
        self.assertEqual(compte.specialite, 'Génie logiciel')
        reponse = self.client.get(reverse('comptes'))
        self.assertContains(reponse, 'Exemple Alice')
        self.assertContains(reponse, 'alice@exemple.test')

    def test_la_personne_creee_peut_se_connecter(self):
        self.envoyer()
        self.client.logout()
        reponse = self.client.post(
            reverse('connexion'),
            {'username': 'alice.exemple', 'password': MOT_DE_PASSE},
            follow=True,
        )
        self.assertRedirects(reponse, reverse('accueil'))
        self.assertContains(reponse, 'Alice Exemple')

    def test_email_deja_utilise_est_refuse_meme_avec_des_majuscules(self):
        for email in ('amina@exemple.test', 'Amina@Exemple.test'):
            with self.subTest(email=email):
                reponse = self.envoyer(email=email)
                self.assertContains(reponse, 'Cette adresse e-mail est déjà utilisée.')
                self.assertFalse(Utilisateur.objects.filter(username='alice.exemple').exists())

    def test_nom_utilisateur_deja_utilise_est_refuse(self):
        reponse = self.envoyer(username='amina')
        self.assertContains(reponse, "Ce nom d'utilisateur est déjà utilisé.", html=True)
        self.assertFalse(Utilisateur.objects.filter(email='alice@exemple.test').exists())

    def test_seule_la_specialite_est_facultative(self):
        for champ in ('last_name', 'first_name', 'username', 'email', 'role', 'password'):
            with self.subTest(champ=champ):
                reponse = self.envoyer(**{champ: ''})
                self.assertFormError(reponse.context['form'], champ, 'Ce champ est obligatoire.')
        self.assertRedirects(self.envoyer(specialite=''), reverse('comptes'))

    def test_etudiant_et_enseignant_sont_refuses(self):
        for utilisateur in (self.etudiant, self.enseignant):
            with self.subTest(role=utilisateur.role):
                self.client.force_login(utilisateur)
                reponse = self.client.get(reverse('comptes'))
                self.assertContains(reponse, 'Accès refusé', status_code=403)

    def test_etudiant_ne_peut_pas_creer_un_compte(self):
        self.client.force_login(self.etudiant)
        reponse = self.client.post(reverse('comptes'), {'username': 'intrus'})
        self.assertEqual(reponse.status_code, 403)

    def test_sans_connexion_redirige_vers_connexion(self):
        reponse = self.client.get(reverse('comptes'))
        self.assertRedirects(reponse, f"{reverse('connexion')}?next={reverse('comptes')}")


class ProfilTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.amina = ComptesTests.creer('amina', Utilisateur.Role.ETUDIANT)
        cls.karim = ComptesTests.creer('karim', Utilisateur.Role.ENSEIGNANT)

    def envoyer(self, **changements):
        donnees = {'last_name': 'Exemple', 'first_name': 'Alice', 'specialite': 'Génie logiciel'}
        donnees.update(changements)
        self.client.force_login(self.amina)
        return self.client.post('/profil/', donnees, follow=True)

    def test_chacun_voit_ses_propres_informations(self):
        for utilisateur, autre in ((self.amina, self.karim), (self.karim, self.amina)):
            with self.subTest(role=utilisateur.role):
                self.client.force_login(utilisateur)
                reponse = self.client.get('/profil/')
                self.assertContains(reponse, f'value="{utilisateur.first_name}"')
                self.assertContains(reponse, utilisateur.email)
                self.assertContains(reponse, utilisateur.get_role_display())
                self.assertNotContains(reponse, autre.email)

    def test_une_modification_est_enregistree_et_confirmee(self):
        reponse = self.envoyer()
        self.assertRedirects(reponse, '/profil/')
        self.assertContains(reponse, 'Vos modifications sont enregistrées.')
        self.amina.refresh_from_db()
        self.assertEqual(self.amina.get_full_name(), 'Alice Exemple')
        self.assertEqual(self.amina.specialite, 'Génie logiciel')
        self.karim.refresh_from_db()
        self.assertEqual(self.karim.first_name, 'Karim')

    def test_role_identifiant_et_email_ne_changent_pas_meme_envoyes_de_force(self):
        self.envoyer(role='responsable', username='pirate', email='pirate@exemple.test')
        self.amina.refresh_from_db()
        self.assertEqual(self.amina.first_name, 'Alice')
        self.assertEqual(self.amina.role, Utilisateur.Role.ETUDIANT)
        self.assertEqual(self.amina.username, 'amina')
        self.assertEqual(self.amina.email, 'amina@exemple.test')

    def test_nom_et_prenom_sont_obligatoires(self):
        for champ in ('last_name', 'first_name'):
            with self.subTest(champ=champ):
                reponse = self.envoyer(**{champ: ''})
                self.assertFormError(reponse.context['form'], champ, 'Ce champ est obligatoire.')
                self.assertNotContains(reponse, 'Vos modifications sont enregistrées.')
                self.amina.refresh_from_db()
                self.assertEqual(self.amina.get_full_name(), 'Amina Fictif')

    def test_la_specialite_est_facultative(self):
        self.assertContains(self.envoyer(specialite=''), 'Vos modifications sont enregistrées.')

    def test_sans_connexion_redirige_vers_connexion(self):
        reponse = self.client.get('/profil/')
        self.assertRedirects(reponse, f"{reverse('connexion')}?next=/profil/")


class MenuTests(TestCase):
    ENTREES = ('Mes sujets', 'Sujets à valider', 'Comptes', 'Catalogue', 'Mon profil')

    def test_le_menu_change_selon_le_role(self):
        attendu = {
            Utilisateur.Role.ETUDIANT: {'Catalogue', 'Mon profil'},
            Utilisateur.Role.ENSEIGNANT: {'Mes sujets', 'Catalogue', 'Mon profil'},
            Utilisateur.Role.RESPONSABLE: {'Sujets à valider', 'Comptes', 'Catalogue', 'Mon profil'},
        }
        for role, presentes in attendu.items():
            with self.subTest(role=role):
                self.client.force_login(ComptesTests.creer(f'menu-{role}', role))
                reponse = self.client.get(reverse('accueil'))
                for entree in self.ENTREES:
                    verifier = self.assertContains if entree in presentes else self.assertNotContains
                    verifier(reponse, entree)
                for lien in ('href="/sujets/a-valider/"', 'href="/comptes/"'):
                    if role == Utilisateur.Role.RESPONSABLE:
                        self.assertContains(reponse, lien)
                    else:
                        self.assertNotContains(reponse, lien)
                self.assertContains(reponse, 'href="/profil/"')
                self.assertContains(reponse, 'Se déconnecter')
                self.assertContains(reponse, f'action="{reverse("deconnexion")}"')


class MiseEnPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.personnes = {role: ComptesTests.creer(f'page-{role}', role) for role in Utilisateur.Role}

    def ouvrir(self, page, role):
        self.client.force_login(self.personnes[role])
        return self.client.get(reverse(page))

    def verifier_entete(self, reponse, status_code=200, menus=1):
        self.assertContains(reponse, '<header', count=1, status_code=status_code)
        self.assertContains(reponse, 'aria-label="Menu principal"', count=menus, status_code=status_code)
        self.assertContains(reponse, 'href="/static/theme.css"', status_code=status_code)

    def test_chaque_page_a_l_en_tete_et_le_menu(self):
        tous = Utilisateur.Role
        enseignant = [Utilisateur.Role.ENSEIGNANT]
        responsable = [Utilisateur.Role.RESPONSABLE]
        pages = {
            'accueil': tous, 'profil': tous,
            'comptes': responsable, 'sujets_a_valider': responsable,
            'mes_sujets': enseignant, 'deposer_sujet': enseignant,
        }
        for page, roles in pages.items():
            for role in roles:
                with self.subTest(page=page, role=role):
                    self.verifier_entete(self.ouvrir(page, role))

    def test_acces_refuse_garde_l_en_tete_et_le_menu(self):
        self.verifier_entete(self.ouvrir('comptes', Utilisateur.Role.ETUDIANT), status_code=403)

    def test_connexion_a_l_en_tete_sans_menu(self):
        self.verifier_entete(self.client.get(reverse('connexion')), menus=0)
        self.verifier_entete(self.ouvrir('connexion', Utilisateur.Role.ETUDIANT), menus=0)

    def test_l_entree_active_est_signalee(self):
        pages = {
            'profil': Utilisateur.Role.ETUDIANT,
            'comptes': Utilisateur.Role.RESPONSABLE,
            'sujets_a_valider': Utilisateur.Role.RESPONSABLE,
            'mes_sujets': Utilisateur.Role.ENSEIGNANT,
            'deposer_sujet': Utilisateur.Role.ENSEIGNANT,
        }
        for page, role in pages.items():
            with self.subTest(page=page):
                # Depuis « Déposer un sujet », l'entrée active reste « Mes sujets ».
                entree = 'mes_sujets' if page == 'deposer_sujet' else page
                reponse = self.ouvrir(page, role)
                self.assertContains(reponse, 'aria-current="page"', count=1)
                self.assertContains(reponse, f'href="{reverse(entree)}" aria-current="page"')
