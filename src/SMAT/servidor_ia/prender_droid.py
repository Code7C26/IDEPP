"""DROID-E3D · Prender todo con un solo clic.

1. Busca el robot y la cámara en el WiFi en el que esté la compu (no hace falta saber las IPs).
2. Abre una página con el link del joystick y un QR para escanearlo con el celular.
3. Baja de la página las fotos de cara de los empleados (para reconocerlos por su nombre).
4. Prende la IA, que mira el video de la cámara y le avisa al robot si falta casco, chaleco o lentes.

Se usa con "Prender DROID-E3D.bat" (doble clic). Antes: prender el robot y la cámara.
"""
import base64
import io
import os
import socket
import sys
import tempfile
import time
import webbrowser

CARPETA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CARPETA)
os.chdir(CARPETA)

from config import buscar_en_la_red  # noqa: E402

ESPERA_MAXIMA_S = 120   # cuánto espera a que aparezcan el robot y la cámara


def encontrar(nombre):
    """Devuelve la IP del equipo (por su nombre .local o preguntando a toda la red), o None."""
    try:
        return socket.getaddrinfo(f"{nombre}.local", None, socket.AF_INET)[0][4][0]
    except OSError:
        return buscar_en_la_red(nombre)


def esperar(nombre, que_es):
    inicio = time.time()
    while time.time() - inicio < ESPERA_MAXIMA_S:
        ip = encontrar(nombre)
        if ip:
            print(f"  OK  {que_es}: {ip}")
            return ip
        print(f"  ... todavía no encuentro {que_es}. ¿Está prendido y en el mismo WiFi que la compu?")
        time.sleep(3)
    return None


def pagina_joystick(link):
    """Arma una página simple con el link del joystick y su QR, y la abre en el navegador."""
    import qrcode
    imagen = qrcode.make(link, box_size=12, border=2)
    datos = io.BytesIO()
    imagen.save(datos, format="PNG")
    qr = base64.b64encode(datos.getvalue()).decode()
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>DROID-E3D · Joystick</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #111; color: #fff; text-align: center; margin: 0; padding: 32px 16px; }}
  h1 {{ margin: 0 0 4px; }} h1 span {{ color: #ff7a00; }}
  p {{ color: #ccc; }}
  img {{ background: #fff; padding: 12px; border-radius: 12px; width: 300px; max-width: 90vw; }}
  a {{ color: #ff7a00; font-size: 1.6em; font-weight: bold; }}
</style></head><body>
<h1>DROID-<span>E3D</span></h1>
<p>Escaneá el QR con el celular para manejar el robot<br>(el celular tiene que estar en el mismo WiFi)</p>
<img src="data:image/png;base64,{qr}" alt="QR del joystick">
<p><a href="{link}">{link}</a></p>
<p>Podés cerrar esta página después de escanear. La IA sigue andando en la otra ventana.</p>
</body></html>"""
    ruta = os.path.join(tempfile.gettempdir(), "droid_joystick.html")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(html)
    webbrowser.open("file:///" + ruta.replace("\\", "/"))


CLOUDFLARED = r"C:\Program Files (x86)\cloudflared\cloudflared.exe"


def abrir_tunel_video():
    """Abre un túnel de Cloudflare (gratis) hacia el video de la IA (http://localhost:8080).

    La página está en internet y el video en esta compu: el túnel le da al video una dirección
    https://....trycloudflare.com que se puede ver desde cualquier lado. Cambia cada vez.
    Devuelve la dirección del video, o None si no pudo."""
    import atexit
    import re
    import subprocess
    import threading
    if not os.path.exists(CLOUDFLARED):
        print("[AVISO] No está instalado cloudflared: la página no va a mostrar el video en vivo.")
        return None
    # Si la ventana anterior se cerró con la X, su túnel quedó abierto: se cierra antes de abrir otro
    subprocess.run(["taskkill", "/F", "/IM", "cloudflared.exe"], capture_output=True)
    print("Abriendo el túnel para el video en vivo...")
    proceso = subprocess.Popen([CLOUDFLARED, "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:8080"],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding="utf-8", errors="replace",
                               creationflags=subprocess.CREATE_NO_WINDOW)
    atexit.register(proceso.terminate)   # al cerrar la IA, se cierra el túnel
    encontrada = []

    def leer():
        for linea in proceso.stdout:   # hay que seguir leyendo siempre, si no el túnel se traba
            hallada = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", linea)
            if hallada and not encontrada:
                encontrada.append(hallada.group(0))

    threading.Thread(target=leer, daemon=True).start()
    for _ in range(60):   # espera hasta 30 s
        if encontrada:
            direccion = encontrada[0] + "/video"
            print(f"  OK  video en vivo: {direccion}")
            return direccion
        time.sleep(0.5)
    print("[AVISO] El túnel no arrancó: la página no va a mostrar el video en vivo.")
    return None


def avisar_video_a_la_pagina(direccion):
    """Guarda la dirección del video en la página (Robot → Dirección del video).

    Eso solo lo puede hacer un encargado: si en .env están DROID_ENCARGADO_USUARIO y
    DROID_ENCARGADO_CLAVE se hace solo; si no, la copia al portapapeles para pegarla a mano."""
    import subprocess
    import requests
    from config import dato
    from conexion_droid import URL
    usuario, clave = dato("DROID_ENCARGADO_USUARIO"), dato("DROID_ENCARGADO_CLAVE")
    if usuario and clave and "127.0.0.1" not in URL:
        try:
            r = requests.post(f"{URL}/login", json={"usuario": usuario, "contrasena": clave}, timeout=90)
            r.raise_for_status()
            token = r.json()["token"]
            r = requests.put(f"{URL}/robot/video", json={"url_video": direccion},
                             headers={"Authorization": f"Bearer {token}"}, timeout=30)
            r.raise_for_status()
            print("  OK  la página ya tiene la dirección del video (Robot → video en vivo)")
            return
        except Exception as error:
            print(f"[AVISO] No pude guardar el video en la página ({error}).")
    subprocess.run("clip", input=direccion, text=True)
    print("  Copié la dirección del video. En la página: Robot → Dirección del video → pegar (Ctrl+V) → Guardar.")


def main():
    print("=" * 50)
    print("  DROID-E3D · Prendiendo todo")
    print("=" * 50)
    print("Buscando el robot y la cámara en el WiFi...")
    ip_robot = esperar("droid-robot", "el robot")
    ip_camara = esperar("droid-camara", "la cámara")

    if not ip_robot:
        print("\nNo encontré el robot. Revisá que esté prendido y conectado al mismo WiFi que la compu.")
        input("Apretá Enter para cerrar...")
        return

    joystick = f"http://{ip_robot}"
    print(f"\nJoystick: {joystick}")
    pagina_joystick(joystick)

    if not ip_camara:
        print("\nNo encontré la cámara: el joystick anda igual, pero la IA no se puede prender.")
        print("Revisá que la cámara tenga luz y esté en el mismo WiFi, y volvé a hacer doble clic.")
        input("Apretá Enter para cerrar...")
        return

    # Le paso las IPs a la IA (tienen prioridad sobre lo que diga el .env)
    os.environ["URL_CAMARA"] = f"http://{ip_camara}/video"
    os.environ["URL_ESP32_ALERTA"] = f"http://{ip_robot}/alerta_seguridad"
    # Video en vivo en la página: la IA lo publica en esta compu (puerto 8080) y el túnel lo saca a internet
    video = abrir_tunel_video()
    if video:
        avisar_video_a_la_pagina(video)

    # Las caras de los empleados se bajan de la página cada vez (así están siempre al día)
    from descargar_rostros import descargar_rostros
    descargar_rostros()

    print("\nPrendiendo la IA (tarda unos segundos)...")
    print("IMPORTANTE: no abras el video de la cámara en el celular: la cámara manda el video a un solo lugar.")
    print("En la ventana del video: P = pausar o seguir detectando · Q = apagar la IA.\n")

    import motor_ia_robot
    motor_ia_robot.iniciar_patrullaje()


if __name__ == "__main__":
    main()
