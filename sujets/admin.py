from django.contrib import admin

from .models import Sujet


@admin.register(Sujet)
class SujetAdmin(admin.ModelAdmin):
    readonly_fields = ("date_depot",)
