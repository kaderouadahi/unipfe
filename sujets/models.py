from django.conf import settings
from django.db import models


class Sujet(models.Model):
    class Etat(models.TextChoices):
        EN_ATTENTE = "en_attente", "En attente"
        VALIDE = "valide", "Validé"
        REJETE = "rejete", "Rejeté"

    titre = models.CharField(max_length=200)
    description = models.TextField()
    specialite = models.CharField("spécialité", max_length=100)
    domaine = models.CharField(max_length=100)
    etat = models.CharField("état", max_length=20, choices=Etat.choices, default=Etat.EN_ATTENTE)
    motif_rejet = models.TextField("motif du rejet", blank=True)
    enseignant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        limit_choices_to={"role": "enseignant"},
    )
    date_depot = models.DateTimeField("date de dépôt", auto_now_add=True)

    def __str__(self):
        return self.titre
