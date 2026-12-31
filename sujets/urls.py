from django.urls import path

from . import views

urlpatterns = [
    path('sujets/a-valider/', views.a_valider, name='sujets_a_valider'),
]
