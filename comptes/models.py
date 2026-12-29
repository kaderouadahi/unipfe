from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ETUDIANT = "etudiant", "Étudiant"
        ENSEIGNANT = "enseignant", "Enseignant"
        RESPONSABLE = "responsable", "Responsable"

    email = models.EmailField("adresse e-mail", unique=True)
    role = models.CharField("rôle", max_length=20, choices=Role.choices)
    specialite = models.CharField("spécialité", max_length=100, blank=True)

    REQUIRED_FIELDS = ["email", "first_name", "last_name", "role"]
