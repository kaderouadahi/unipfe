# unipfe
UniPFE : plateforme de gestion des projets de fin d'études

## Prérequis

- Python 3.10 ou plus
- Git

## Installation sur Windows

```powershell
git clone https://github.com/kaderouadahi/unipfe
cd unipfe
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py createsuperuser
.venv\Scripts\python manage.py runserver
```

## Installation sur Mac et Linux

```bash
git clone https://github.com/kaderouadahi/unipfe
cd unipfe
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

## Premier compte responsable

La commande `createsuperuser` pose des questions. Répondez ainsi :

| Question | Valeur à saisir |
| --- | --- |
| Nom d’utilisateur | un nom simple, par exemple `responsable` |
| Adresse e-mail | votre adresse e-mail, par exemple `responsable@example.com` |
| Prénom | votre prénom |
| Nom | votre nom |
| Rôle | `responsable`, en minuscules |
| Password, puis Password (again) | votre mot de passe, deux fois. Rien ne s’affiche pendant la saisie. |

## Données fictives

Cinq comptes et six sujets inventés, pour essayer la plateforme sans tout créer à la main.
Après `migrate`, lancez une seule commande :

```powershell
.venv\Scripts\python manage.py charger_donnees
```

Sur Mac et Linux : `.venv/bin/python manage.py charger_donnees`.

### Les comptes

| Nom d’utilisateur | Rôle | Spécialité |
| --- | --- | --- |
| `demo.responsable` | Responsable | aucune |
| `demo.enseignant1` | Enseignant | Génie logiciel |
| `demo.enseignant2` | Enseignant | aucune |
| `demo.etudiant1` | Étudiant | Génie logiciel |
| `demo.etudiant2` | Étudiant | Génie civil |

Ces comptes n’ouvrent pas `/admin/`. Pour cette page, utilisez le compte créé avec `createsuperuser`.

### Le mot de passe

Les cinq comptes ont le même mot de passe. La commande le tire au hasard, l’affiche dans le terminal et l’écrit avec les noms d’utilisateur dans `comptes_fictifs.txt`, à la racine du projet.
Ce fichier reste sur votre ordinateur : Git l’ignore. Chaque membre a donc son propre mot de passe.

### Les sujets

Trois sujets sont validés, deux sont en attente et un est rejeté avec un motif.

### Relancer la commande

La relancer ne crée pas de doublon. Elle remet les comptes et les sujets d’exemple dans leur état de départ et donne un nouveau mot de passe.
Vos autres comptes et sujets ne changent pas. Un sujet d’exemple dont le titre a été modifié est gardé, et l’original est créé de nouveau.

## Lancer le site

Après `runserver`, ouvrez http://127.0.0.1:8000/admin/ et connectez-vous avec ce compte.
Pour arrêter le serveur, faites `Ctrl+C`.

## Clé secrète

Le fichier `secret_key.txt` se crée tout seul au premier lancement.
Ne le partagez pas. Git l’ignore.
