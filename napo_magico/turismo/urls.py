from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("destinos/", views.destinos, name="destinos"),
    path("destinos/<int:pk>/", views.destino_detalle, name="destino_detalle"),
    path("planifica/", views.planifica, name="planifica"),
]
