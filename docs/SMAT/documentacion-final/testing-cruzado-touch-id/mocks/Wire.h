#pragma once
#include "Arduino.h"
// Bus I2C simulado: solo responde la pantalla (0x27)
class SimWire {
 public:
  uint8_t dir = 0;
  void begin(int, int) {}
  void beginTransmission(uint8_t d) { dir = d; }
  uint8_t endTransmission() { return dir == 0x27 ? 0 : 2; }
};
extern SimWire Wire;
