"""Fallas que encontró el testing cruzado del 01/12/2026 (docs/SMAT/documentacion-final/TESTING-CRUZADO.md).
Cada prueba repite el caso que falló, para que no vuelva a pasar."""
import re

from conftest import api, sesion
from test_ingles import TEXTOS, en_ingles


def _preguntar(pag, texto):
    """Le escribe una pregunta al asistente de la página pública y devuelve su respuesta."""
    pag.get_by_placeholder(re.compile("Escribí tu pregunta|Type your question")).fill(texto)
    pag.get_by_role("button", name=re.compile("^(Enviar|Send)$")).click()
    pag.wait_for_timeout(300)
    return pag.get_by_role("dialog").locator("div.mr-8").last.inner_text()


def test_bug02_el_asistente_responde_que_epp_controla(base_limpia, abrir):
    """CP-26: «¿Qué EPP controla el robot?» respondía qué es DROID-E3D, no casco, chaleco y lentes."""
    pag = abrir(None, "/")
    pag.get_by_role("button", name="Abrir las preguntas frecuentes").click()
    assert "Casco, chaleco y lentes" in _preguntar(pag, "¿Qué EPP controla el robot?")
    assert "Casco, chaleco y lentes" in _preguntar(pag, "que controla")
    assert "$1.400.000" in _preguntar(pag, "cuanto sale")
    assert "No tengo esa respuesta" in _preguntar(pag, "¿Quién ganó el mundial?")   # CP-27: no inventa
    en_ingles(pag)
    pag.get_by_role("button", name="Open frequently asked questions").click()
    assert "Helmet, vest and goggles" in _preguntar(pag, "What does it detect?")
    assert "consent" in _preguntar(pag, "What about photos of faces?")
    assert not pag.errores


def test_bug03_la_auditoria_no_muestra_codigos_internos(base_limpia, abrir):
    """CP-10: el detalle decía «Incidencia #4 (sin_chaleco, Zona B)» y en inglés quedaba en castellano."""
    token = sesion("maria")["token"]
    activa = api("/incidents?estado=activa&limit=1", token)["incidencias"][0]
    api(f"/incidents/{activa['id']}/resolver", token, datos={}, metodo="PUT")
    api(f"/incidents/{activa['id']}/comentarios", token, datos={"texto": "Revisado en la recorrida"})

    pag = abrir("maria", "/app/auditoria")
    pag.wait_for_timeout(800)
    tabla = pag.locator("table").inner_text()
    assert "sin_" not in tabla
    assert re.search(r"Incidencia #\d+ \(Sin (casco|chaleco|lentes), Zona [A-D]\)", tabla)

    en_ingles(pag)
    tabla = pag.locator("table").inner_text()
    assert re.search(r"Alert #\d+ \(No (helmet|vest|goggles), Zone [A-D]\)", tabla)
    assert "Alert #" in tabla and "Revisado en la recorrida" in tabla     # el comentario lo escribió una persona: no se traduce
    assert "Incidencia" not in tabla and "sin_" not in tabla
    assert not pag.errores


def test_bug04_en_ingles_la_hora_no_queda_con_p_m(base_limpia, abrir):
    """CP-24: en inglés las fechas mostraban «02:38 p. m.»."""
    pag = abrir("maria", "/app/incidencias")
    en_ingles(pag)
    textos = pag.evaluate(TEXTOS)
    assert not [t for t in textos if re.search(r"[ap]\.\s*m\.", t)]
    assert [t for t in textos if re.fullmatch(r"\d\d/\d\d/\d{4}, \d\d:\d\d (AM|PM)", t)]


def test_bug05_la_ruta_no_acepta_la_misma_zona_dos_veces_seguidas(base_limpia, abrir):
    """CP-18: se podía guardar «Zona D, Zona D»: el robot se quedaba el doble en esa zona sin que nadie lo notara."""
    pag = abrir("maria", "/app/robot")
    pag.get_by_label("Zona a agregar").select_option(label="Zona D")   # la ruta de ejemplo termina en la Zona D
    pag.get_by_role("button", name="Agregar").click()
    assert pag.get_by_text("Hay dos paradas seguidas en la misma zona").is_visible()
    assert pag.get_by_role("button", name="Guardar ruta").is_disabled()
    # Cambiando el orden se puede guardar
    pag.get_by_role("button", name="Subir").nth(3).click()      # A, B, C, D, D -> A, B, D, C, D
    assert not pag.get_by_text("Hay dos paradas seguidas en la misma zona").is_visible()
    assert pag.get_by_role("button", name="Guardar ruta").is_enabled()
    assert not pag.errores
