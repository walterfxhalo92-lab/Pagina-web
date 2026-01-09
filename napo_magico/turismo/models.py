from django.db import models
import re


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nombre


class Destino(models.Model):
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name="destinos"
    )
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200, blank=True, null=True)
    imagen = models.ImageField(upload_to="destinos/", blank=True, null=True)

    # Puedes dejar URLField, solo vamos a limpiar lo que pegas
    mapa_url = models.URLField(blank=True, null=True)

    destacado = models.BooleanField(default=False)

    def __str__(self):
        return self.nombre

    def save(self, *args, **kwargs):
        """
        Limpia el mapa_url:
        - Si pegan un <iframe ...>, extrae solo el src="..."
        - Quita espacios, comillas y saltos raros
        """
        if self.mapa_url:
            texto = str(self.mapa_url).strip()

            # Si el usuario pegó un iframe, extraer src=""
            match = re.search(r'src="([^"]+)"', texto)
            if match:
                texto = match.group(1).strip()

            # Quitar comillas si quedaron
            texto = texto.strip('"').strip("'")

            self.mapa_url = texto

        super().save(*args, **kwargs)


# 🔹 MODELO AGREGADO
class Galeria(models.Model):
    destino = models.ForeignKey(
        Destino,
        on_delete=models.CASCADE,
        related_name="galeria"
    )
    imagen = models.ImageField(upload_to="galeria/")

    def __str__(self):
        return f"Imagen de {self.destino.nombre}"
