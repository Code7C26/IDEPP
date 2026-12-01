// Prueba de la rueda DERECHA sola (motor B del driver TB6612FNG).
// La hace girar hacia adelante a toda velocidad sin parar, para revisar por qué va lenta.
// La rueda izquierda (motor A) queda quieta.

const int PIN_PWMB = 10;  // velocidad motor B
const int PIN_BIN1 = 42;  // sentido de giro
const int PIN_BIN2 = 47;  // sentido de giro
const int PIN_STBY = 41;  // en HIGH el driver funciona

// Pines del motor A: los dejamos en bajo para que la izquierda no se mueva
const int PIN_PWMA = 18;
const int PIN_AIN1 = 39;
const int PIN_AIN2 = 40;

void setup() {
  Serial.begin(115200);

  pinMode(PIN_PWMA, OUTPUT);
  pinMode(PIN_AIN1, OUTPUT);
  pinMode(PIN_AIN2, OUTPUT);
  digitalWrite(PIN_PWMA, LOW);
  digitalWrite(PIN_AIN1, LOW);
  digitalWrite(PIN_AIN2, LOW);

  pinMode(PIN_PWMB, OUTPUT);
  pinMode(PIN_BIN1, OUTPUT);
  pinMode(PIN_BIN2, OUTPUT);
  pinMode(PIN_STBY, OUTPUT);

  // Motor B adelante, velocidad máxima (sin PWM: el pin queda siempre en alto)
  digitalWrite(PIN_BIN1, HIGH);
  digitalWrite(PIN_BIN2, LOW);
  digitalWrite(PIN_PWMB, HIGH);
  digitalWrite(PIN_STBY, HIGH);
}

void loop() {
  Serial.println("Rueda derecha (motor B) girando adelante a toda velocidad");
  delay(2000);
}
