from django.urls import path

from . import views

urlpatterns = [
    path('sujets/a-valider/', views.a_valider, name='sujets_a_valider'),
    path('sujets/mes-sujets/', views.mes_sujets, name='mes_sujets'),
    path('sujets/deposer/', views.deposer, name='deposer_sujet'),
]
