from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Utilisateur


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("UniPFE", {"fields": ("role", "specialite")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("UniPFE", {"fields": ("email", "first_name", "last_name", "role", "specialite")}),
    )
