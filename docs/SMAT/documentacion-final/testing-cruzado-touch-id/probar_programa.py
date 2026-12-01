"""Testing cruzado (01/12/2026): corre el programa de la notebook de Touch ID («prueba main code») con un puerto serie de mentira.
Le pasa lo que el firmware imprime de verdad (salida del simulador) y muestra qué anota en asistencia.csv."""
import contextlib, io, json, os, re, runpy, shutil, sys, tempfile, traceback, types

sys.stdout.reconfigure(encoding="utf-8")

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
PROGRAMA = os.path.join(RAIZ, "src", "TOUCH-ID", "prueba main code")   # el programa de Touch ID, sin cambios
SALIDAS = os.path.join(AQUI, "salidas")                                 # lo que imprimió el firmware en el simulador

def lineas_serie(log):
    """Las líneas que el firmware mandó por el puerto serie en una corrida del simulador."""
    return [re.sub(r"^\[\s*[\d.]+s\] SERIAL ", "", l.rstrip("\n")) for l in open(os.path.join(SALIDAS, log), encoding="utf-8") if " SERIAL " in l]

def correr(nombre, lineas, empleados={"1": "Lucia Gomez", "2": "Martin Perez"}, falla_puerto=False, baudios_equipo=115200):
    carpeta = tempfile.mkdtemp(prefix="touch-")
    if empleados is not None:
        json.dump(empleados, open(os.path.join(carpeta, "empleados.json"), "w", encoding="utf-8"))
    pedidos = {}
    class Serial:
        def __init__(self, puerto, baudios, timeout=None):
            pedidos.update(puerto=puerto, baudios=baudios)
            if falla_puerto:
                raise OSError(f"could not open port '{puerto}': FileNotFoundError")
            self.pendientes = [(l + "\r\n").encode() for l in lineas]
        def readline(self):
            if not self.pendientes: raise KeyboardInterrupt   # se terminó la prueba
            return self.pendientes.pop(0)
    sys.modules["serial"] = types.SimpleNamespace(Serial=Serial)
    salida = io.StringIO(); antes = os.getcwd(); os.chdir(carpeta)
    try:
        with contextlib.redirect_stdout(salida):
            try:
                runpy.run_path(PROGRAMA, run_name="__main__")
            except KeyboardInterrupt:
                pass
            except Exception:
                print("ERROR: " + traceback.format_exc().strip().splitlines()[-1])
    finally:
        os.chdir(antes)
    csv = os.path.join(carpeta, "asistencia.csv")
    print(f"===== {nombre}")
    print(f"  abre {pedidos.get('puerto')} a {pedidos.get('baudios')} baudios (el firmware usa {baudios_equipo})")
    for l in salida.getvalue().strip().splitlines(): print("  programa>", l)
    print("  asistencia.csv:", open(csv, encoding="utf-8").read().strip().replace("\n", " | ") if os.path.exists(csv) else "(no se creó)")
    shutil.rmtree(carpeta)

reales = lineas_serie("TC-03-ingreso-huella.log") + lineas_serie("TC-04-egreso-huella.log")
correr("TP-01 lo que manda el firmware real (ingreso y egreso de Lucía)", reales)
correr("TP-02 mismo caso con el formato que espera el programa (ID:1)", ["ID:1", "ID:1"])
correr("TP-03 dos ingresos seguidos (A y A) en el formato esperado", ["ID:1", "ID:1", "ID:1"])
correr("TP-04 huella con número sin nombre en empleados.json", ["ID:4"])
correr("TP-05 falta empleados.json", ["ID:1"], empleados=None)
correr("TP-06 el equipo está en otro puerto (no COM3)", ["ID:1"], falla_puerto=True)
