#pragma once
#include "Arduino.h"
#define makeKeymap(x) ((char*)x)
#define NO_KEY '\0'
// Teclado simulado: devuelve las teclas de la cola de la prueba, en orden
class Keypad {
 public:
  Keypad(char*, byte*, byte*, byte, byte) {}
  char getKey() {
    sim::procesar();
    if (!sim::cola.empty() && sim::cola.front().tipo == "tecla") {
      char c = sim::cola.front().valor[0];
      sim::cola.pop_front();
      sim::registrar(std::string("TECLA ") + c);
      return c;
    }
    return NO_KEY;
  }
};
