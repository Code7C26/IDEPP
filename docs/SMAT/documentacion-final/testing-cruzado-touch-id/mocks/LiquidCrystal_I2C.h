#pragma once
#include "Arduino.h"
// Pantalla 16x2 simulada: guarda lo que se ve y lo anota en el registro cada vez que cambia
class LiquidCrystal_I2C {
 public:
  std::string fila[2] = {std::string(16, ' '), std::string(16, ' ')};
  int x = 0, y = 0;
  LiquidCrystal_I2C(uint8_t, int, int) {}
  void init() {}
  void backlight() {}
  void clear() { fila[0] = fila[1] = std::string(16, ' '); x = y = 0; }
  void setCursor(int cx, int cy) { x = cx; y = cy; }
  void print(const String& t) { escribir(t.s); }
  void print(const char* t) { escribir(t); }
  void escribir(const std::string& t) {
    for (char c : t) { if (x < 16) fila[y][x] = c; x++; }
    ultima = "LCD [" + fila[0] + "] [" + fila[1] + "]";
    sim::pantalla = ultima;   // se anota cuando la pantalla queda quieta (sim::volcar), no a medio escribir
  }
  std::string ultima;
};
