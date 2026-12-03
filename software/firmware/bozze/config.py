#InESPugnabile - configurazione
#Tutti i valori da cambiare stanno qui: pin, soglie, tempi, PIN, Wi-Fi e MQTT.

#================ PIN DELL'ESP32 ================
#Scheda: Zerynth EVA-ZM1 (ESP32-WROOM-32SE). Numeri GPIO dell'ESP32.
#Da controllare sulla piedinatura della EVA prima di cablare.

#Bus I2C condiviso: OLED (0x3C), TSL2561 (0x39), MPU-6050 (0x68)
PIN_SDA = 21
PIN_SCL = 22

#Tastierino 4x4: righe in uscita, colonne in ingresso con pull-up interno.
#Le colonne NON possono stare su 34-39 (non hanno pull-up interno).
#GPIO 0 e 2 sono pin di boot: come colonne con pull-up non danno problemi,
#basta non tenere premuto un tasto della colonna 4 (A-D) durante l'accensione.
PIN_RIGHE = (32, 33, 13, 5)
PIN_COLONNE = (14, 15, 2, 0)

#Semaforo LED
PIN_LED_ROSSO = 26
PIN_LED_GIALLO = 12             #GPIO 12 deve essere basso all'avvio: il LED verso GND lo tiene basso
PIN_LED_VERDE = 25

#Buzzer piezo (PWM)
PIN_BUZZER = 27

#Sensori digitali: sui pin di solo ingresso 34, 36, 39 (il 35 e' libero)
PIN_HALL = 34
PIN_IR_OGGETTO = 36
PIN_PIR = 39

#DHT22 (dato su un filo)
PIN_DHT22 = 4

#Motori
PIN_SERVO = 18
PIN_STEPPER = (16, 17, 19, 23)   #IN1, IN2, IN3, IN4 dell'ULN2003

#================ LIVELLI DEI SENSORI DIGITALI ================
#True se il sensore manda 0 quando "vede" qualcosa.
#HW-201: uscita bassa con ostacolo. HW-484: di solito alta col magnete, confermare al passo 5.
HALL_ATTIVO_BASSO = False
IR_ATTIVO_BASSO = True
PIR_ATTIVO_BASSO = False

#================ PIN DI APERTURA ================
PIN_SEGRETO = "1234"
LUNGHEZZA_MAX_PIN = 8
TENTATIVI_MAX = 3
BLOCCO_MS = 30000               #blocco del tastierino dopo troppi errori

#================ PORTA E SERRATURA ================
#Servo del chiavistello
ANGOLO_SBLOCCATO = 0
ANGOLO_BLOCCATO = 90
ATTESA_SERVO_MS = 600           #tempo per far arrivare il servo in posizione

#Stepper sull'asse della cerniera: 4096 mezzi passi = 1 giro, 90 gradi = 1024
PASSI_APERTURA = 1024
MARGINE_PASSI = 200             #apertura: passi entro cui il magnete deve staccarsi; chiusura: passi in più concessi
INTERVALLO_STEPPER_MS = 5       #un mezzo passo ogni 5 ms: 90 gradi in circa 5 s, con piu' coppia alla partenza
PASSI_ACCOSTO = 60              #passi dopo lo scatto del Hall: la porta deve appoggiarsi alla battuta, da tarare
VERSO_APERTURA = 1              #-1 se il motore apre girando al contrario

#================ ALLARMI ================
SOGLIA_LUCE_LUX = 5.0           #luce dentro il caveau chiuso: porta forzata
SOGLIA_SCOSSA_G = 0.15          #variazione di accelerazione che fa scattare l'allarme
LETTURE_SCOSSA = 3              #letture consecutive sopra soglia prima dell'allarme
SOGLIA_UMIDITA = 70.0           #oltre questa umidita' il display mostra un avviso
DURATA_SIRENA_MS = 60000        #la sirena si ferma da sola dopo un minuto

#================ RISPARMIO ENERGETICO ================
TIMEOUT_INATTIVITA_MS = 30000   #senza movimento davanti, display e semaforo si spengono

#================ RETE ================
USA_RETE = True
WIFI_SSID = "nome-rete"
WIFI_PASSWORD = "password"
TIMEOUT_WIFI_MS = 10000

MQTT_CLIENT_ID = "inespugnabile-g25"
MQTT_BROKER = "broker.hivemq.com"
MQTT_PREFISSO = "unisa_iot/g25/inespugnabile/"
MQTT_TOPIC_STATO = MQTT_PREFISSO + "stato"
MQTT_TOPIC_EVENTI = MQTT_PREFISSO + "eventi"
MQTT_TOPIC_COMANDI = MQTT_PREFISSO + "comandi"
INTERVALLO_PUBBLICAZIONE_MS = 5000
INTERVALLO_RIPROVA_RETE_MS = 30000

#================ VARI ================
INTERVALLO_DHT22_MS = 10000     #mai sotto i 2000 ms
DURATA_MESSAGGIO_MS = 2000      #quanto restano sul display i messaggi come "PIN errato"
INTERVALLO_STAMPA_MS = 2000     #stampa dello stato sul terminale di Thonny
