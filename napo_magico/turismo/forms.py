from django import forms
from .models import Categoria

class PlanificaForm(forms.Form):
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        empty_label="Selecciona una categoría",
        required=False,
        label="¿Qué te interesa?"
    )

    dias = forms.ChoiceField(
        choices=[("1", "1 día"), ("2", "2 días"), ("3", "3+ días")],
        required=False,
        label="¿Cuántos días vas?"
    )

    presupuesto = forms.ChoiceField(
        choices=[("bajo", "Bajo"), ("medio", "Medio"), ("alto", "Alto")],
        required=False,
        label="Presupuesto"
    )

    transporte = forms.ChoiceField(
        choices=[("publico", "Transporte público"), ("auto", "Auto / moto"), ("tour", "Tour / guía")],
        required=False,
        label="¿Cómo te movilizas?"
    )
