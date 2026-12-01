// Corre el firmware de Touch ID (prueba_sensor.ino, sin cambios) en la PC con un guion de eventos.
// Uso: sim.exe guion.txt   ->  imprime, con el tiempo virtual, lo que muestra la pantalla, lo que sale por el
// puerto serie y las teclas. Líneas del guion:
//   sensor 0|1            el sensor de huella responde o no al arrancar
//   huella <id> <persona> huella ya guardada en el sensor
//   tecla <c>             se aprieta una tecla
//   dedo <persona>        alguien apoya el dedo (persona "error" = falla de comunicación, "mala" = imagen mala)
//   quitar                retira el dedo (después de que el sensor lo leyó)
//   esperar <ms>          pasa el tiempo sin hacer nada
#include <fstream>
#include <iostream>
#include <sstream>
#include "Arduino.h"
#include "Wire.h"

SimSerial Serial;
SimWire Wire;
namespace sim {
unsigned long ahora = 0;
std::deque<Evento> cola;
std::string dedo;
int sondeosVacios = 0;
std::string pantalla, pantallaAnotada;
bool sensorConectado = true, dedoLeido = false;
std::map<int, std::string> huellas;
struct Fin {};
void escribir(const std::string& l) {
  char t[32]; std::snprintf(t, sizeof t, "[%7.2fs] ", ahora / 1000.0);
  std::cout << t << l << "\n";
}
// La pantalla se anota cuando queda quieta (antes de esperar, de leer una tecla o de anotar otra cosa)
void volcar() { if (pantalla != pantallaAnotada) { escribir(pantalla); pantallaAnotada = pantalla; } }
void registrar(const std::string& l) { volcar(); escribir(l); }
void procesar() {
  volcar();
  while (!cola.empty()) {
    Evento& e = cola.front();
    if (e.tipo == "dedo") { dedo = e.valor; dedoLeido = false; registrar("DEDO apoya " + dedo); cola.pop_front(); return; }
    if (e.tipo == "quitar") { if (!dedoLeido) return; dedo.clear(); registrar("DEDO retira"); cola.pop_front(); continue; }
    if (e.tipo == "esperar") {
      if (e.ms == 0) e.ms = ahora + std::stoul(e.valor) + 1;
      if (ahora >= e.ms) { cola.pop_front(); continue; }
      return;
    }
    return;   // una tecla: la toma getKey()
  }
  if (++sondeosVacios > 4000) throw Fin{};
}
}
unsigned long millis() { return sim::ahora; }
void delay(unsigned long ms) { sim::volcar(); sim::ahora += ms; }

#include "prueba_sensor.ino"

int main(int argc, char** argv) {
  std::ifstream f(argv[1]);
  std::string l;
  while (std::getline(f, l)) {
    std::istringstream in(l);
    std::string tipo, a, b;
    in >> tipo >> a >> b;
    if (tipo.empty() || tipo[0] == '#') continue;
    if (tipo == "sensor") sim::sensorConectado = a == "1";
    else if (tipo == "huella") sim::huellas[std::stoi(a)] = b;
    else sim::cola.push_back({tipo, a, 0});
  }
  try {
    setup();
    while (true) { loop(); sim::ahora += 1; }
  } catch (sim::Fin&) {
    sim::registrar("FIN (sin más eventos) · pantalla final: " + lcd.ultima);
  }
}
