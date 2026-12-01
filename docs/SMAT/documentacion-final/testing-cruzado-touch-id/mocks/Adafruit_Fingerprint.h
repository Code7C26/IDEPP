#pragma once
#include "Arduino.h"
#define FINGERPRINT_OK 0x00
#define FINGERPRINT_PACKETRECIEVEERR 0x01
#define FINGERPRINT_NOFINGER 0x02
#define FINGERPRINT_IMAGEFAIL 0x03
#define FINGERPRINT_IMAGEMESS 0x06
#define FINGERPRINT_ENROLLMISMATCH 0x0A
#define FINGERPRINT_NOTFOUND 0x09

// Sensor de huella simulado. sim::dedo dice quién apoya el dedo; las huellas guardadas son id -> persona.
namespace sim { extern bool sensorConectado, dedoLeido; extern std::map<int, std::string> huellas; }
class Adafruit_Fingerprint {
 public:
  uint16_t fingerID = 0, templateCount = 0;
  std::string captura[3];
  explicit Adafruit_Fingerprint(HardwareSerial*) {}
  void begin(long) {}
  bool verifyPassword() { return sim::sensorConectado; }
  uint8_t getTemplateCount() { templateCount = (uint16_t)sim::huellas.size(); return FINGERPRINT_OK; }
  uint8_t getImage() {
    sim::procesar();
    if (sim::dedo.empty()) return FINGERPRINT_NOFINGER;
    sim::dedoLeido = true;
    if (sim::dedo == "error") return FINGERPRINT_PACKETRECIEVEERR;
    return FINGERPRINT_OK;
  }
  uint8_t image2Tz(uint8_t slot = 1) {
    if (sim::dedo == "mala") return FINGERPRINT_IMAGEMESS;
    captura[slot] = sim::dedo;
    return FINGERPRINT_OK;
  }
  uint8_t fingerFastSearch() {
    for (auto& h : sim::huellas) if (h.second == captura[1]) { fingerID = (uint16_t)h.first; return FINGERPRINT_OK; }
    return FINGERPRINT_NOTFOUND;
  }
  uint8_t createModel() { return captura[1] == captura[2] ? FINGERPRINT_OK : FINGERPRINT_ENROLLMISMATCH; }
  uint8_t storeModel(uint16_t id) {
    bool pisa = sim::huellas.count(id) > 0;
    sim::registrar("SENSOR guarda id " + std::to_string(id) + " = " + captura[1] +
                   (pisa ? "  (PISA la huella de " + sim::huellas[id] + ")" : ""));
    sim::huellas[id] = captura[1];
    return FINGERPRINT_OK;
  }
};
