from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Categoria, Destino, Galeria

import requests
from django.conf import settings

from .forms import PlanificaForm


def inicio(request):
    destacados = Destino.objects.filter(destacado=True)
    return render(request, "turismo/inicio.html", {
        "destacados": destacados
    })


# ✅ DESTINOS CON BÚSQUEDA
def destinos(request):
    q = request.GET.get("q", "").strip()

    categorias = Categoria.objects.all().prefetch_related("destinos")

    if q:
        # filtramos destinos por texto sin romper la página
        for c in categorias:
            c.destinos_filtrados = c.destinos.filter(
                Q(nombre__icontains=q) | Q(ubicacion__icontains=q)
            )
    else:
        for c in categorias:
            c.destinos_filtrados = c.destinos.all()

    return render(request, "turismo/destinos.html", {
        "categorias": categorias,
        "q": q
    })


# ✅ DETALLE DE DESTINO
def destino_detalle(request, pk):
    destino = get_object_or_404(
        Destino.objects
        .select_related("categoria")
        .prefetch_related("galeria"),
        pk=pk
    )

    # 🔹 Sugerencias: otros destinos de la misma categoría
    sugerencias = (
        Destino.objects
        .filter(categoria=destino.categoria)
        .exclude(pk=destino.pk)
        .order_by("-destacado")[:4]
    )

    return render(request, "turismo/detalle_destino.html", {
        "destino": destino,
        "imagenes": destino.galeria.all(),
        "sugerencias": sugerencias
    })


# 🔹 PLANIFICA TU VIAJE (CLIMA + RECOMENDACIONES)
def planifica(request):
    # ---------------- CLIMA ----------------
    ciudad_q = "Tena,EC"
    weather_context = {}

    api_key = getattr(settings, "OPENWEATHER_API_KEY", None)
    if api_key:
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": ciudad_q,
                "appid": api_key,
                "units": "metric",
                "lang": "es"
            }
            r = requests.get(url, params=params, timeout=10)
            data = r.json()

            if r.status_code == 200:
                weather_context = {
                    "ciudad": "Tena, Ecuador",
                    "temp": round(data["main"]["temp"], 1),
                    "feels_like": round(data["main"]["feels_like"], 1),
                    "humidity": data["main"]["humidity"],
                    "description": data["weather"][0]["description"].capitalize(),
                }
            else:
                weather_context = {
                    "weather_error": f"No se pudo obtener el clima. Error: {data.get('message', 'desconocido')}"
                }
        except Exception:
            weather_context = {
                "weather_error": "Error de conexión al consultar el clima. Revisa internet o la API Key."
            }
    else:
        weather_context = {
            "weather_error": "No hay API Key configurada para el clima (OpenWeather)."
        }

    # ---------------- FORM + RECOMENDACIONES ----------------
    recomendaciones = []
    tips = []

    form = PlanificaForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        categoria = form.cleaned_data.get("categoria")
        dias = form.cleaned_data.get("dias")
        presupuesto = form.cleaned_data.get("presupuesto")
        transporte = form.cleaned_data.get("transporte")

        qs = Destino.objects.all()

        if categoria:
            qs = qs.filter(categoria=categoria)

        if dias == "1":
            qs = qs[:3]
        elif dias == "2":
            qs = qs[:6]
        elif dias == "3":
            qs = qs[:9]

        recomendaciones = list(qs)

        if presupuesto == "bajo":
            tips.append("Tip: con presupuesto bajo, prioriza destinos cercanos y lleva snacks.")
        elif presupuesto == "alto":
            tips.append("Tip: con presupuesto alto, puedes incluir tour guiado y hospedaje ecológico.")

        if transporte == "publico":
            tips.append("Tip: revisa horarios y confirma accesos, algunos lugares requieren caminata.")
        elif transporte == "auto":
            tips.append("Tip: lleva combustible suficiente y pregunta por rutas en buen estado.")

    context = {
        **weather_context,
        "form": form,
        "recomendaciones": recomendaciones,
        "tips": tips,
    }

    return render(request, "turismo/planifica.html", context)
