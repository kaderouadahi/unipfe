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

## Lancer le site

Après `runserver`, ouvrez http://127.0.0.1:8000/admin/ et connectez-vous avec ce compte.
Pour arrêter le serveur, faites `Ctrl+C`.

## Clé secrète

Le fichier `secret_key.txt` se crée tout seul au premier lancement.
Ne le partagez pas. Git l’ignore.
