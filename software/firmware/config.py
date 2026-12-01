#InESPugnabile - configurazione
#Tutti i valori da cambiare stanno qui. Il file cresce a ogni passo: contiene solo
#i componenti gia' provati. La versione completa di riferimento e' in bozze/config.py.

#================ PIN DELL'ESP32 ================
#Scheda: Zerynth EVA-ZM1 (ESP32-WROOM-32SE). Numeri GPIO dell'ESP32.

#Semaforo LED (modulo con le resistenze gia' montate)
PIN_LED_ROSSO = 26
PIN_LED_GIALLO = 12             #GPIO 12 deve essere basso all'avvio: il LED verso GND lo tiene basso
PIN_LED_VERDE = 25

#Buzzer piezo (PWM)
PIN_BUZZER = 27

#Tastierino 4x4: righe in uscita, colonne in ingresso con pull-up interno.
#Le colonne NON possono stare su 34-39 (quei pin non hanno pull-up interno).
#GPIO 0 e 2 sono pin di avvio: come colonne con pull-up non danno problemi,
#basta non tenere premuto un tasto della colonna A-D mentre la scheda si accende.
PIN_RIGHE = (32, 33, 13, 5)     #R1, R2, R3, R4
PIN_COLONNE = (14, 15, 2, 0)    #C1, C2, C3, C4

#Bus I2C condiviso: per ora solo il display OLED (0x3C).
#Piu' avanti sullo stesso bus arrivano TSL2561 (0x39) e MPU-6050 (0x68).
PIN_SDA = 21
PIN_SCL = 22

#================ TEMPI E VALORI ================
INTERVALLO_LAMPEGGIO_MS = 400   #mezzo periodo del lampeggio del semaforo
VOLUME_BUZZER = 512             #duty del PWM mentre suona: 0-1023, 512 = circa 50%
DURATA_LOGO_MS = 2500           #quanto resta il logo sul display all'accensione
DEBOUNCE_TASTI_MS = 50          #un tasto conta solo se resta stabile per questo tempo

#================ PIN ================
LUNGHEZZA_MAX_PIN = 8           #cifre massime del PIN (sul display una casella per cifra)
