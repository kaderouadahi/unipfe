from django.urls import path

from . import views

urlpatterns = [
    path('catalogue/', views.catalogue, name='catalogue'),
    path('sujets/a-valider/', views.a_valider, name='sujets_a_valider'),
    path('sujets/<int:sujet_id>/decider/', views.decider, name='decider_sujet'),
    path('sujets/mes-sujets/', views.mes_sujets, name='mes_sujets'),
    path('sujets/deposer/', views.deposer, name='deposer_sujet'),
    path('sujets/<int:sujet_id>/modifier/', views.modifier, name='modifier_sujet'),
        path('catalogue/<int:sujet_id>/', views.fiche, name='fiche_sujet'),
]
