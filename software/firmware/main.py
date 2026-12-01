#InESPugnabile - programma principale, costruito un componente alla volta
#PASSO 4: semaforo + buzzer + display OLED + tastierino.
#
#File da caricare sulla scheda con Thonny:
#  gia' caricati: componenti_base.py, semaforo.py, buzzer.py, ssd1306.py, logo.py
#  nuovi: tastierino.py, icone.py
#  da sovrascrivere: display_oled.py (nuovo layout), config.py, main.py
#Poi aprire main.py DALLA SCHEDA e premere Run.
#
#Collegamenti:
#- semaforo, buzzer e display come prima
#- tastierino: cavo piatto da 8 fili. Con i tasti verso di voi, da sinistra:
#  R1 -> GPIO 32, R2 -> GPIO 33, R3 -> GPIO 13, R4 -> GPIO 5,
#  C1 -> GPIO 14, C2 -> GPIO 15, C3 -> GPIO 2,  C4 -> GPIO 0
#  (niente resistenze: le colonne usano il pull-up interno dell'ESP32)
#
#Cosa si deve vedere: logo, poi la schermata CHIUSA. Da qui comanda il tastierino:
#- cifre 0-9: bip e schermata PIN, una casella per cifra (in questa prova le cifre si vedono);
#- *  : cancella l'ultima cifra scritta;
#- #  : schermata APERTA "ACCESSO OK", semaforo verde e quattro note salenti;
#- A  : schermata CHIUSA, semaforo rosso fisso e due note discendenti;
#- B  : schermata GUASTO, giallo lampeggiante e tre note uguali;
#- C  : schermata ALLARME, rosso lampeggiante e sirena;
#- D  : spegne semaforo, buzzer e display (risparmio energetico); un tasto qualsiasi li riaccende.
#Sul terminale si legge ogni tasto premuto: provateli tutti e 16, ognuno deve dare il suo simbolo.
#Con Stop in Thonny si spegne tutto.

from machine import Pin, I2C
import time

import config
import icone
from semaforo import Semaforo
from buzzer import Buzzer
import buzzer as suoni
from display_oled import DisplayOLED
from tastierino import Tastierino4x4

#================ OGGETTI ================

semaforo = Semaforo(config.PIN_LED_ROSSO, config.PIN_LED_GIALLO, config.PIN_LED_VERDE,
                    config.INTERVALLO_LAMPEGGIO_MS)
buzzer = Buzzer(config.PIN_BUZZER, config.VOLUME_BUZZER)
tastierino = Tastierino4x4(config.PIN_RIGHE, config.PIN_COLONNE, config.DEBOUNCE_TASTI_MS)

#Un solo bus I2C per tutti i dispositivi I2C della cassaforte
i2c = I2C(0, scl=Pin(config.PIN_SCL), sda=Pin(config.PIN_SDA), freq=400000)
print("Dispositivi I2C trovati:", [hex(indirizzo) for indirizzo in i2c.scan()])
display = DisplayOLED(i2c)

#================ VARIABILI GLOBALI ================

#Legenda dei tasti in basso sul display
CANCELLA = "* CANC"
CONFERMA = "# OK"

#Cosa mostra il display adesso: "CHIUSA", "PIN", "APERTA", "GUASTO", "ALLARME"
schermata = "CHIUSA"
cifre = ""              #cifre scritte (prova: il PIN vero arrivera' con gestore_pin.py)

#================ FUNZIONI DEL PROGRAMMA ================

def gestisci_tasto(tasto):
    #Prova del tastierino: ogni tasto fa qualcosa di visibile con i componenti gia' approvati
    global schermata, cifre
    print("TASTO:", tasto)
    display.accendi()                   #dopo D il display era spento

    if tasto in "0123456789":
        if len(cifre) < config.LUNGHEZZA_MAX_PIN:
            cifre = cifre + tasto
        schermata = "PIN"
        buzzer.suona(suoni.SUONO_TASTO)
    elif tasto == "*":
        cifre = cifre[:-1]              #toglie solo l'ultima cifra
        schermata = "PIN"
        buzzer.suona(suoni.SUONO_TASTO)
    elif tasto == "#":
        cifre = ""
        schermata = "APERTA"
        semaforo.imposta(Semaforo.VERDE)
        buzzer.suona(suoni.SUONO_PIN_OK)
    elif tasto == "A":
        cifre = ""
        schermata = "CHIUSA"
        semaforo.imposta(Semaforo.ROSSO)
        buzzer.suona(suoni.SUONO_CHIUSURA)
    elif tasto == "B":
        schermata = "GUASTO"
        semaforo.imposta(Semaforo.GIALLO, lampeggia=True)
        buzzer.suona(suoni.SUONO_GUASTO)
    elif tasto == "C":
        schermata = "ALLARME"
        semaforo.imposta(Semaforo.ROSSO, lampeggia=True)
        buzzer.suona_sirena()
    elif tasto == "D":
        semaforo.spegni()
        buzzer.ferma()
        display.spegni()

def aggiorna_display():
    #Si puo' chiamare a ogni giro: DisplayOLED ridisegna solo se la schermata cambia
    if schermata == "PIN":
        nota = "%d/%d" % (len(cifre), config.LUNGHEZZA_MAX_PIN)
        display.mostra_pin(cifre, config.LUNGHEZZA_MAX_PIN, nascondi=False, nota=nota,
                           sinistra=CANCELLA, destra=CONFERMA)
    elif schermata == "APERTA":
        display.mostra_stato("APERTA", icone.LUCCHETTO_APERTO, "ACCESSO OK", "BENTORNATO",
                             destra="A CHIUDI")
    elif schermata == "GUASTO":
        display.mostra_stato("GUASTO", icone.INGRANAGGIO, "CONTROLLA", "LA PORTA")
    elif schermata == "ALLARME":
        display.mostra_stato("ALLARME", icone.AVVISO, "INSERISCI", "IL PIN")
    else:
        display.mostra_stato("CHIUSA", icone.LUCCHETTO_CHIUSO, "DIGITA", "IL PIN")

#================ PROGRAMMA PRINCIPALE ================

print("InESPugnabile - passo 4: semaforo + buzzer + display + tastierino")

#Logo all'accensione. L'attesa e' fuori dal ciclo principale: succede una volta sola all'avvio.
display.mostra_logo()
time.sleep_ms(config.DURATA_LOGO_MS)

try:
    while True:
        adesso = time.ticks_ms()
        tasto = tastierino.aggiorna(adesso)     #None se nessun tasto nuovo
        if tasto is not None:
            gestisci_tasto(tasto)
        aggiorna_display()
        semaforo.aggiorna(adesso)               #fa lampeggiare il LED quando serve
        buzzer.aggiorna(adesso)                 #passa alla nota successiva quando e' il momento
except KeyboardInterrupt:
    semaforo.spegni()
    buzzer.ferma()
    display.pulisci()
    print("Programma fermato")
