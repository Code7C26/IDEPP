// Prueba: las DOS ruedas giran juntas hacia adelante, DESPACIO, sin parar.
// Va a media velocidad para que el driver no se caliente. Levantá las ruedas del piso.
// Los dos motores estaban cableados al revés, por eso los pines de sentido van invertidos
// (AIN1 LOW / AIN2 HIGH y BIN1 LOW / BIN2 HIGH).

const int PIN_PWMA = 18;  // velocidad motor A
const int PIN_AIN1 = 39;  // sentido motor A
const int PIN_AIN2 = 40;
const int PIN_PWMB = 10;  // velocidad motor B
const int PIN_BIN1 = 42;  // sentido motor B
const int PIN_BIN2 = 47;
const int PIN_STBY = 41;  // en HIGH el driver funciona

const int FRECUENCIA_PWM = 1000;  // veces por segundo que se prende y apaga la señal
const int RESOLUCION_PWM = 8;     // la velocidad va de 0 a 255
const int VELOCIDAD = 120;        // LENTA: casi la mitad de 255. Subir de a poco si no arrancan.

void setup() {
  Serial.begin(115200);

  pinMode(PIN_AIN1, OUTPUT);
  pinMode(PIN_AIN2, OUTPUT);
  pinMode(PIN_BIN1, OUTPUT);
  pinMode(PIN_BIN2, OUTPUT);
  pinMode(PIN_STBY, OUTPUT);
  ledcAttach(PIN_PWMA, FRECUENCIA_PWM, RESOLUCION_PWM);
  ledcAttach(PIN_PWMB, FRECUENCIA_PWM, RESOLUCION_PWM);

  // Los dos motores adelante (invertidos porque sus cables están al revés)
  digitalWrite(PIN_AIN1, LOW);
  digitalWrite(PIN_AIN2, HIGH);
  digitalWrite(PIN_BIN1, LOW);
  digitalWrite(PIN_BIN2, HIGH);

  ledcWrite(PIN_PWMA, VELOCIDAD);
  ledcWrite(PIN_PWMB, VELOCIDAD);
  digitalWrite(PIN_STBY, HIGH);
}

void loop() {
  Serial.println("Las dos ruedas adelante, despacio (velocidad " + String(VELOCIDAD) + " de 255)");
  delay(2000);
}
