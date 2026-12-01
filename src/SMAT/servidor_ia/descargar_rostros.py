"""Baja de la página de DROID-E3D las fotos de cara de cada empleado, para que la IA los reconozca.

Las guarda en fotos_trabajadores/<Nombre>/ (esa carpeta NO se sube a GitHub: son datos personales).
Cada vez que se corre, borra las fotos que había bajado antes (web_*.jpg) y baja las de ahora: si alguien sacó su foto o lo
dieron de baja en la página, la IA deja de reconocerlo (lo pide docs/API.md, Ley 25.326).

El nombre de la carpeta es el mismo que tiene el empleado en la página: así, cuando la IA lo
reconoce, la alerta queda a su nombre en Incidencias.

Uso:  python descargar_rostros.py   (también lo hace solo "Prender DROID-E3D.bat")
"""
import os
import re

import requests

from conexion_droid import CLAVE, URL

CARPETA = os.path.dirname(os.path.abspath(__file__))
CARPETA_FOTOS = os.path.join(CARPETA, "fotos_trabajadores")


def nombre_de_carpeta(nombre):
    """Saca los caracteres que Windows no deja usar en el nombre de una carpeta."""
    return re.sub(r'[<>:"/\\|?*]', "", nombre).strip() or "sin_nombre"


def descargar_rostros():
    """Devuelve True si pudo actualizar las fotos. Si falla, deja las que había."""
    if not CLAVE or "127.0.0.1" in URL:
        print("[AVISO] La IA no está conectada a la página (falta DROID_URL o YOLO_API_KEY en .env).")
        return False
    print("[INFO] Bajando las fotos de los empleados desde la página...")
    try:
        respuesta = requests.get(f"{URL}/rostros", headers={"X-API-KEY": CLAVE}, timeout=60)
        respuesta.raise_for_status()
        empleados = respuesta.json()["rostros"]
    except Exception as error:
        print(f"[AVISO] No pude bajar las fotos ({error}). Uso las que ya había.")
        return False

    # Nada de copias viejas: se borran SOLO las fotos que bajó este programa (se llaman web_*.jpg).
    # Las que alguien haya puesto a mano (por ejemplo con registrar_trabajador.py) no se tocan.
    if os.path.isdir(CARPETA_FOTOS):
        for nombre in os.listdir(CARPETA_FOTOS):
            carpeta = os.path.join(CARPETA_FOTOS, nombre)
            if not os.path.isdir(carpeta):
                continue
            for archivo in os.listdir(carpeta):
                if archivo.startswith("web_"):
                    os.remove(os.path.join(carpeta, archivo))
            if not os.listdir(carpeta):
                os.rmdir(carpeta)   # quedó vacía: era de alguien que ya no está en la página

    for empleado in empleados:
        carpeta = os.path.join(CARPETA_FOTOS, nombre_de_carpeta(empleado["nombre"]))
        os.makedirs(carpeta, exist_ok=True)
        bajadas = 0
        for numero, foto in enumerate(empleado["fotos"], start=1):
            # Las fotos vienen como /uploads/rostros/... y se piden en {URL}/uploads/... (URL ya trae /api)
            direccion = foto if foto.startswith("http") else URL + foto
            try:
                r = requests.get(direccion, headers={"X-API-KEY": CLAVE}, timeout=30)
                r.raise_for_status()
            except Exception:
                continue
            with open(os.path.join(carpeta, f"web_{numero}.jpg"), "wb") as archivo:
                archivo.write(r.content)
            bajadas += 1
        print(f"[INFO]   {empleado['nombre']}: {bajadas} fotos")
    print(f"[INFO] Listo: {len(empleados)} empleados con fotos.")
    return True


if __name__ == "__main__":
    descargar_rostros()
