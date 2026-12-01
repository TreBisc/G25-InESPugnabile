#InESPugnabile - il caveau connesso
#Progetto Internet of Things, gruppo G25. Programma principale.
#
#Caricare con Thonny TUTTI i file .py di questa cartella nella radice dell'ESP32.
#Pin, soglie, PIN e rete si cambiano in config.py.

from machine import Pin, I2C
import time

import config
from tastierino import Tastierino4x4
from display_oled import DisplayOLED
from semaforo import Semaforo
from buzzer import Buzzer
from sensori_digitali import SensoreHall, SensoreIR, SensorePIR
from sensore_dht22 import SensoreDHT22
from sensore_luce import SensoreLuceTSL2561
from sensore_movimento import AccelerometroMPU6050
from servo import ServoSG90
from stepper import Stepper28BYJ48
from porta import Porta
from gestore_pin import GestorePIN
from allarmi import GestoreAllarmi
from cassaforte import Cassaforte

#================ INIZIALIZZAZIONE ================

print("InESPugnabile - avvio")

#Un solo bus I2C per OLED, TSL2561 e MPU-6050
i2c = I2C(0, scl=Pin(config.PIN_SCL), sda=Pin(config.PIN_SDA), freq=400000)
print("Dispositivi I2C trovati:", [hex(indirizzo) for indirizzo in i2c.scan()])
#Attesi: 0x39 (TSL2561), 0x3c (OLED), 0x68 (MPU-6050)

#Interfaccia sul fronte
display = DisplayOLED(i2c)
display.mostra(("InESPugnabile", "Avvio...", "", "", "", ""))
tastierino = Tastierino4x4(config.PIN_RIGHE, config.PIN_COLONNE)
semaforo = Semaforo(config.PIN_LED_ROSSO, config.PIN_LED_GIALLO, config.PIN_LED_VERDE)
buzzer = Buzzer(config.PIN_BUZZER)

#Sensori
hall = SensoreHall(config.PIN_HALL, config.HALL_ATTIVO_BASSO)
ir_porta = SensoreIR(config.PIN_IR_PORTA, config.IR_ATTIVO_BASSO, "Porta a 90")
ir_oggetto = SensoreIR(config.PIN_IR_OGGETTO, config.IR_ATTIVO_BASSO, "Oggetto")
pir = SensorePIR(config.PIN_PIR, config.PIR_ATTIVO_BASSO)
dht22 = SensoreDHT22(config.PIN_DHT22, config.INTERVALLO_DHT22_MS)
sensore_luce = SensoreLuceTSL2561(i2c)
accelerometro = AccelerometroMPU6050(i2c, soglia_g=config.SOGLIA_SCOSSA_G,
                                     letture_allarme=config.LETTURE_SCOSSA)

#Motori e porta
servo = ServoSG90(config.PIN_SERVO)
stepper = Stepper28BYJ48(*config.PIN_STEPPER, intervallo=config.INTERVALLO_STEPPER_MS)
porta = Porta(stepper, servo, hall, ir_porta,
              angolo_sbloccato=config.ANGOLO_SBLOCCATO,
              angolo_bloccato=config.ANGOLO_BLOCCATO,
              attesa_servo=config.ATTESA_SERVO_MS,
              passi_apertura=config.PASSI_APERTURA,
              margine_passi=config.MARGINE_PASSI,
              verso_apertura=config.VERSO_APERTURA)

#Logica
gestore_pin = GestorePIN(config.PIN_SEGRETO, config.LUNGHEZZA_MAX_PIN,
                         config.TENTATIVI_MAX, config.BLOCCO_MS)
allarmi = GestoreAllarmi(accelerometro, sensore_luce, hall,
                         config.SOGLIA_LUCE_LUX, config.DURATA_SIRENA_MS)

#Rete (facoltativa: senza Wi-Fi la cassaforte funziona lo stesso)
rete = None
if config.USA_RETE:
    from rete import ConnessioneRete
    display.mostra(("InESPugnabile", "Connessione...", "", "", "", ""))
    rete = ConnessioneRete(config.WIFI_SSID, config.WIFI_PASSWORD,
                           config.MQTT_CLIENT_ID, config.MQTT_BROKER,
                           config.MQTT_TOPIC_COMANDI,
                           config.TIMEOUT_WIFI_MS, config.INTERVALLO_RIPROVA_RETE_MS)
    rete.connetti()

cassaforte = Cassaforte(porta, gestore_pin, allarmi, tastierino, display, semaforo, buzzer,
                        dht22, pir, ir_oggetto, rete,
                        timeout_inattivita=config.TIMEOUT_INATTIVITA_MS,
                        soglia_umidita=config.SOGLIA_UMIDITA,
                        durata_messaggio=config.DURATA_MESSAGGIO_MS,
                        intervallo_pubblicazione=config.INTERVALLO_PUBBLICAZIONE_MS,
                        topic_stato=config.MQTT_TOPIC_STATO,
                        topic_eventi=config.MQTT_TOPIC_EVENTI)

#================ VARIABILI GLOBALI ================

t_stampa = time.ticks_ms()

#================ FUNZIONI DEL PROGRAMMA ================

def stampa_stato(adesso):
    global t_stampa
    if time.ticks_diff(adesso, t_stampa) >= config.INTERVALLO_STAMPA_MS:
        t_stampa = adesso
        print(cassaforte)

#================ PROGRAMMA PRINCIPALE ================

print("InESPugnabile pronta")

while True:
    adesso = time.ticks_ms()
    cassaforte.aggiorna(adesso)
    stampa_stato(adesso)
