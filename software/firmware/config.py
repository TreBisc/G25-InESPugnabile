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

#Bus I2C condiviso: display OLED (0x3C) e sensore di luce TSL2561 (0x39).
#Piu' avanti sullo stesso bus arriva l'MPU-6050 (0x68).
PIN_SDA = 21
PIN_SCL = 22
INDIRIZZO_TSL2561 = 0x39        #con ADDR scollegato; 0x29 se ADDR e' a GND, 0x49 se e' a 3V3

#Sensori digitali, su pin di solo ingresso (il 35 e' libero).
#Sulla EVA-ZM1 il GPIO 36 e' scritto VP e il GPIO 39 e' scritto VN: NON sono alimentazioni.
PIN_HALL = 34
PIN_IR_OGGETTO = 36             #scritto VP sulla scheda
PIN_PIR = 39                    #scritto VN sulla scheda

#DHT22: dato su un filo solo, in ingresso e in uscita
PIN_DHT22 = 4

#================ LIVELLI DEI SENSORI DIGITALI ================
#True se il sensore manda 0 quando "vede" qualcosa. Se un sensore risponde al contrario si cambia qui.
HALL_ATTIVO_BASSO = False       #HW-484: di solito 1 col magnete vicino, da confermare col vostro modulo
IR_ATTIVO_BASSO = True          #HW-201: 0 con un ostacolo davanti
PIR_ATTIVO_BASSO = False        #HC-SR501: 1 quando vede movimento

#================ TEMPI E VALORI ================
INTERVALLO_LAMPEGGIO_MS = 400   #mezzo periodo del lampeggio del semaforo
VOLUME_BUZZER = 512             #duty del PWM mentre suona: 0-1023, 512 = circa 50%
DURATA_LOGO_MS = 2500           #quanto resta il logo sul display all'accensione
DEBOUNCE_TASTI_MS = 50          #un tasto conta solo se resta stabile per questo tempo

INTERVALLO_DHT22_MS = 10000     #ogni quanto si legge il DHT22, mai sotto i 2000 ms
PAUSA_TASTI_MS = 3000           #il DHT22 aspetta che il tastierino sia fermo da questo tempo
MARGINE_UMIDITA = 2.0           #l'avviso si spegne solo quando l'umidita' scende di tanto sotto la soglia
INTERVALLO_LUCE_MS = 500        #una misura del TSL2561 dura 402 ms: inutile leggere piu' spesso
ASSESTAMENTO_MS = 1500          #dopo la chiusura si aspetta questo tempo, poi si misura il riferimento

#================ SOGLIE DINAMICHE ================
#nome: (valore iniziale, minimo, massimo). Si cambiano a scheda accesa (soglie.py).
#Il valore salvato in soglie.json vince su quello iniziale: per tornare a questi, cancellare il file.
#Le soglie della scossa si aggiungono qui nel passo dell'accelerometro.
SOGLIE = {
    "timeout_inattivita_ms": (30000, 5000, 600000),     #senza movimento e senza tasti si spegne tutto
    "durata_sirena_ms": (60000, 5000, 300000),          #poi la sirena tace, ma l'allarme resta
    "umidita": (70.0, 20.0, 95.0),                      #% oltre cui il display avvisa
    "luce_lux": (5.0, 0.5, 1000.0),                     #lux in piu' del riferimento a riposo: allarme
}

#================ PIN ================
LUNGHEZZA_MAX_PIN = 8           #cifre massime del PIN (sul display una casella per cifra)
