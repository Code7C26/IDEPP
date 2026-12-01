// Reemplazo mínimo de Arduino para correr el firmware de Touch ID en la PC (testing cruzado).
// Reloj virtual: delay() avanza el tiempo. Los eventos de la prueba (teclas, dedos) salen de una cola.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <map>
#include <string>
#include <vector>

typedef uint8_t byte;
#define HEX 16
#define DEC 10
#define SERIAL_8N1 0x800001c

class String {
 public:
  std::string s;
  String() {}
  String(const char* c) : s(c ? c : "") {}
  String(const std::string& c) : s(c) {}
  String(char c) : s(1, c) {}
  String(int v) : s(std::to_string(v)) {}
  String(unsigned int v) : s(std::to_string(v)) {}
  String(long v) : s(std::to_string(v)) {}
  String(unsigned long v) : s(std::to_string(v)) {}
  unsigned int length() const { return (unsigned int)s.size(); }
  String substring(unsigned int a, unsigned int b) const {
    if (a >= s.size()) return String();
    if (b > s.size()) b = (unsigned int)s.size();
    return String(s.substr(a, b - a));
  }
  long toInt() const { return std::atol(s.c_str()); }
  String& operator+=(char c) { s += c; return *this; }
  String& operator+=(const String& o) { s += o.s; return *this; }
  bool operator==(const String& o) const { return s == o.s; }
  bool operator==(const char* o) const { return s == o; }
  bool operator!=(const char* o) const { return s != o; }
  bool operator!=(const String& o) const { return s != o.s; }
  const char* c_str() const { return s.c_str(); }
};
inline String operator+(const String& a, const String& b) { return String(a.s + b.s); }
inline String operator+(const String& a, const char* b) { return String(a.s + b); }
inline String operator+(const char* a, const String& b) { return String(std::string(a) + b.s); }

// ---------- Reloj y cola de eventos de la prueba ----------
struct Evento { std::string tipo; std::string valor; unsigned long ms; };
namespace sim {
extern unsigned long ahora;
extern std::deque<Evento> cola;
extern std::string dedo;            // "" = sin dedo; si no, la persona que apoya el dedo (o "error", "mala")
extern int sondeosVacios;
extern std::string pantalla;
void volcar();
void procesar();                    // aplica dedos / esperas de la cabeza de la cola
void registrar(const std::string& linea);
}
unsigned long millis();
void delay(unsigned long ms);

// ---------- Serial ----------
class SimSerial {
 public:
  std::string linea;
  void begin(long) {}
  void begin(long, int, int, int) {}
  template <typename T> void print(const T& v) { linea += texto(v); }
  void print(int v, int base) { char b[16]; std::snprintf(b, sizeof b, base == 16 ? "%X" : "%d", v); linea += b; }
  template <typename T> void println(const T& v) { print(v); println(); }
  void println(int v, int base) { print(v, base); println(); }
  void println() { sim::registrar("SERIAL " + linea); linea.clear(); }
 private:
  static std::string texto(const String& v) { return v.s; }
  static std::string texto(const char* v) { return v; }
  static std::string texto(char v) { return std::string(1, v); }
  template <typename T> static std::string texto(const T& v) { return std::to_string(v); }
};
extern SimSerial Serial;
class HardwareSerial : public SimSerial { public: explicit HardwareSerial(int) {} };
