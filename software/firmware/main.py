#InESPugnabile - programma principale, costruito un componente alla volta
#PASSO 8: luce nel caveau con il TSL2561 (GY-2561) e riferimento a riposo.
#
#File da caricare sulla scheda con Thonny:
#  nuovo: sensore_luce.py
#  da sovrascrivere: config.py, main.py
#  tutti gli altri sono gia' sulla scheda
#Poi aprire main.py DALLA SCHEDA e premere Run.
#
#Collegamenti nuovi (gli altri come ai passi 5 e 7), a scheda scollegata:
#  GY-2561  VCC -> 3V3 (mai 5V)
#  GY-2561  GND -> GND
#  GY-2561  SDA -> GPIO 21, lo stesso filo del display
#  GY-2561  SCL -> GPIO 22, lo stesso filo del display
#  ADDR e INT (se ci sono) restano scollegati.
#
#Cosa si deve vedere:
#- all'avvio "Dispositivi I2C trovati" contiene 0x39 e 0x3c;
#- D tre volte (SENSORI, AMBIENTE, LUCE): lux di adesso e riferimento a riposo;
#- COPRIRE BENE il sensore, avvicinare il magnete al Hall e aspettare 2 s: sul terminale
#  "LUCE: riferimento a riposo". Scoprendo il sensore parte l'ALLARME, causa LUCE;
#- A spegne l'allarme e rimisura il riferimento con la luce che c'e' in quel momento.
#  Sul banco, a sensore scoperto, basta un'ombra che si sposta per l'allarme: per provare il resto
#  allontanare il magnete (porta aperta = niente sorveglianza) o alzare la soglia;
#- B due volte: soglie di umidita' e luce. Nella Shell  soglia:luce_lux=200  vale subito;
#- tutto il resto come al passo 7.
#Con Stop in Thonny si spegne tutto.

from machine import Pin, I2C
import sys
import time
import uselect

import config
import icone
from semaforo import Semaforo
from buzzer import Buzzer
import buzzer as suoni
from display_oled import DisplayOLED
from tastierino import Tastierino4x4
from sensori_digitali import SensoreHall, SensoreIR, SensorePIR
from sensore_dht22 import SensoreDHT22
from sensore_luce import SensoreLuceTSL2561
from soglie import GestoreSoglie

#================ OGGETTI ================

semaforo = Semaforo(config.PIN_LED_ROSSO, config.PIN_LED_GIALLO, config.PIN_LED_VERDE,
                    config.INTERVALLO_LAMPEGGIO_MS)
buzzer = Buzzer(config.PIN_BUZZER, config.VOLUME_BUZZER)
tastierino = Tastierino4x4(config.PIN_RIGHE, config.PIN_COLONNE, config.DEBOUNCE_TASTI_MS)

hall = SensoreHall(config.PIN_HALL, config.HALL_ATTIVO_BASSO)
ir_oggetto = SensoreIR(config.PIN_IR_OGGETTO, config.IR_ATTIVO_BASSO, "Oggetto")
pir = SensorePIR(config.PIN_PIR, config.PIR_ATTIVO_BASSO)
dht22 = SensoreDHT22(config.PIN_DHT22, config.INTERVALLO_DHT22_MS)

soglie = GestoreSoglie(config.SOGLIE)

#Comandi dalla Shell di Thonny: poll() dice se c'e' del testo in arrivo, senza aspettare
tastiera_pc = uselect.poll()
tastiera_pc.register(sys.stdin, uselect.POLLIN)

#Un solo bus I2C per tutti i dispositivi I2C della cassaforte
i2c = I2C(0, scl=Pin(config.PIN_SCL), sda=Pin(config.PIN_SDA), freq=400000)
print("Dispositivi I2C trovati:", [hex(indirizzo) for indirizzo in i2c.scan()])
display = DisplayOLED(i2c)
sensore_luce = SensoreLuceTSL2561(i2c, config.INDIRIZZO_TSL2561, config.INTERVALLO_LUCE_MS)

#================ VARIABILI GLOBALI ================

#Legenda dei tasti in basso sul display
CANCELLA = "* CANC"
CONFERMA = "# OK"

#Situazione della cassaforte, decide il semaforo: "CHIUSA", "APERTA", "GUASTO", "ALLARME"
stato = "CHIUSA"
#Cosa mostra il display: "STATO" (la situazione qui sopra), "PIN" o una delle schermate qui sotto
SCHERMATE_D = ("SENSORI", "AMBIENTE", "LUCE")       #il tasto D le scorre
SCHERMATE_B = ("SOGLIE", "SOGLIE 2")                #il tasto B le scorre
schermata = "STATO"
cifre = ""              #cifre scritte (prova: il PIN vero arrivera' con gestore_pin.py)

causa_allarme = ""      #"LUCE", oppure "PROVA" se e' stato il tasto C
inizio_allarme = 0      #da quando suona la sirena
inizio_taratura = 0     #da quando si aspetta per misurare il riferimento a riposo
umidita_alta = False    #avviso, non e' un allarme: niente sirena

#Risparmio energetico
sveglio = True
ultima_attivita = time.ticks_ms()
ultimo_tasto = time.ticks_ms()

#================ FUNZIONI DEL PROGRAMMA ================

def stato_porta():
    #Lo stato vero della porta, secondo il sensore Hall
    return "CHIUSA" if hall.porta_chiusa() else "APERTA"

def sveglia(adesso):
    #Qualcuno e' davanti o e' successo qualcosa: si riaccende tutto e riparte il conto dell'inattivita'
    global sveglio, ultima_attivita
    ultima_attivita = adesso
    if not sveglio:
        sveglio = True
        display.accendi()
        print("CASSAFORTE: sveglia")

def controlla_inattivita(adesso):
    global sveglio, schermata, cifre
    if not sveglio or stato == "ALLARME":
        return
    if time.ticks_diff(adesso, ultima_attivita) >= soglie.valore("timeout_inattivita_ms"):
        sveglio = False
        schermata = "STATO"
        cifre = ""                      #un PIN lasciato a meta' non deve restare scritto
        display.spegni()
        print("CASSAFORTE: riposo")

def stampa_sensore(sensore):
    #Valore del pin accanto al significato: cosi' si capisce se un livello in config.py e' al contrario
    print("SENSORE", sensore, "(pin = %d)" % sensore.pin.value())

def leggi_sensori(adesso):
    #aggiorna() restituisce True solo quando il sensore cambia stato
    global stato, schermata
    if hall.aggiorna():
        stampa_sensore(hall)
        sveglia(adesso)
        if stato != "ALLARME":          #l'allarme non si spegne muovendo la porta
            stato = stato_porta()
            if schermata == "PIN":
                schermata = "STATO"
            if stato == "CHIUSA":
                avvia_taratura(adesso)
                buzzer.suona(suoni.SUONO_CHIUSURA)
    if ir_oggetto.aggiorna():
        stampa_sensore(ir_oggetto)
    if pir.aggiorna():
        stampa_sensore(pir)
    if pir.movimento():                 #finche' vede movimento il conto riparte
        sveglia(adesso)

def leggi_ambiente(adesso):
    #La lettura ferma la scheda per circa 270 ms: un tasto andrebbe perso e una nota durerebbe
    #troppo, quindi si aspetta che il tastierino sia fermo e che il buzzer taccia
    if buzzer.sta_suonando() or time.ticks_diff(adesso, ultimo_tasto) < config.PAUSA_TASTI_MS:
        return
    if dht22.leggi(adesso):             #decide lui se e' passato abbastanza tempo
        print(dht22)

def controlla_umidita():
    #Si controlla a ogni giro, cosi' una soglia cambiata vale subito.
    #Il margine evita che l'avviso si accenda e si spenga di continuo vicino alla soglia
    global umidita_alta
    soglia = soglie.valore("umidita")
    if dht22.umidita is None:
        umidita_alta = False
    elif not umidita_alta and dht22.umidita > soglia:
        umidita_alta = True
        print("UMIDITA' ALTA: %.1f %%" % dht22.umidita)
    elif umidita_alta and dht22.umidita <= soglia - config.MARGINE_UMIDITA:
        umidita_alta = False
        print("UMIDITA' TORNATA NORMALE")

def avvia_taratura(adesso):
    #Porta appena chiusa: il riferimento vecchio si butta, quello nuovo lo misura controlla_luce()
    global inizio_taratura
    sensore_luce.riferimento = None
    inizio_taratura = adesso

def attiva_allarme(causa, adesso):
    #La sirena la fa partire aggiorna_sirena()
    global stato, schermata, cifre, causa_allarme, inizio_allarme
    stato = "ALLARME"
    schermata = "STATO"
    cifre = ""
    causa_allarme = causa
    inizio_allarme = adesso
    sveglia(adesso)
    print("ALLARME:", causa)

def controlla_luce(adesso):
    #Si sorveglia solo a porta chiusa, e solo quando arriva una misura nuova.
    #Al passo 14 questa parte passera' in allarmi.py
    if not sensore_luce.leggi(adesso) or stato != "CHIUSA":
        return
    if sensore_luce.riferimento is None:
        if time.ticks_diff(adesso, inizio_taratura) >= config.ASSESTAMENTO_MS:
            sensore_luce.calibra()
            print("LUCE: riferimento a riposo %.1f lux" % sensore_luce.riferimento)
    elif sensore_luce.luce_entrata(soglie.valore("luce_lux")):
        print(sensore_luce)
        attiva_allarme("LUCE", adesso)

def leggi_comando():
    #Una riga scritta nella Shell, oppure None se non e' arrivato niente
    if tastiera_pc.poll(0):
        return sys.stdin.readline().strip()
    return None

def gestisci_comando(comando):
    if comando.startswith("soglia:") and "=" in comando:
        nome, valore = comando[7:].split("=", 1)
        if soglie.imposta(nome.strip(), valore.strip()):
            print("SOGLIA CAMBIATA:", nome, "=", soglie.valore(nome.strip()))
        else:
            print("SOGLIA RIFIUTATA:", comando)
    elif comando == "soglie":
        print(soglie)
    elif comando:
        print("Comando sconosciuto:", comando)

def prossima(schermate):
    #La schermata dopo quella di adesso; la prima se il display mostrava altro
    if schermata not in schermate:
        return schermate[0]
    return schermate[(schermate.index(schermata) + 1) % len(schermate)]

def gestisci_tasto(tasto, adesso):
    #Prova dei componenti gia' approvati: ogni tasto fa qualcosa di visibile
    global stato, schermata, cifre, ultimo_tasto
    print("TASTO:", tasto)
    sveglia(adesso)
    ultimo_tasto = adesso

    if tasto in "0123456789":
        if len(cifre) < config.LUNGHEZZA_MAX_PIN:
            cifre = cifre + tasto
        schermata = "PIN"
        buzzer.suona(suoni.SUONO_TASTO)
    elif tasto == "*":
        cifre = cifre[:-1]              #toglie solo l'ultima cifra
        schermata = "PIN"
        buzzer.suona(suoni.SUONO_TASTO)
    elif tasto == "B":
        schermata = prossima(SCHERMATE_B)
        buzzer.suona(suoni.SUONO_TASTO)
    elif tasto == "D":
        schermata = prossima(SCHERMATE_D)
        buzzer.suona(suoni.SUONO_TASTO)
    else:
        cifre = ""
        schermata = "STATO"
        if tasto == "#":
            stato = "APERTA"
            buzzer.suona(suoni.SUONO_PIN_OK)
        elif tasto == "A":
            stato = stato_porta()
            avvia_taratura(adesso)              #altrimenti la stessa luce rifarebbe subito l'allarme
            buzzer.suona(suoni.SUONO_TASTO)     #ferma anche la sirena
        elif tasto == "C":
            attiva_allarme("PROVA", adesso)

def aggiorna_sirena(adesso):
    #La sirena suona per la durata scelta, poi tace: l'allarme resta su display e semaforo
    if (stato == "ALLARME" and
            time.ticks_diff(adesso, inizio_allarme) < soglie.valore("durata_sirena_ms")):
        buzzer.suona_sirena()
    elif buzzer.ripeti:
        buzzer.ferma()

def aggiorna_semaforo():
    #Si puo' chiamare a ogni giro: Semaforo scrive sui pin solo se il colore cambia
    if not sveglio:
        semaforo.spegni()
    elif stato == "APERTA":
        semaforo.imposta(Semaforo.VERDE)
    elif stato == "GUASTO":
        semaforo.imposta(Semaforo.GIALLO, lampeggia=True)
    elif stato == "ALLARME":
        semaforo.imposta(Semaforo.ROSSO, lampeggia=True)
    else:
        semaforo.imposta(Semaforo.ROSSO)

def aggiorna_display():
    #Si puo' chiamare a ogni giro: DisplayOLED ridisegna solo se la schermata cambia
    if schermata == "PIN":
        nota = "%d/%d" % (len(cifre), config.LUNGHEZZA_MAX_PIN)
        display.mostra_pin(cifre, config.LUNGHEZZA_MAX_PIN, nascondi=False, nota=nota,
                           sinistra=CANCELLA, destra=CONFERMA)
    elif schermata == "SENSORI":
        display.mostra_stato("SENSORI", icone.INGRANAGGIO,
                             "PORTA " + stato_porta(),
                             "CAVEAU " + ("PIENO" if ir_oggetto.ostacolo() else "VUOTO"),
                             sinistra="D ALTRI", destra="A ESCI")
    elif schermata == "AMBIENTE":
        if dht22.temperatura is None:
            riga1, riga2 = "NESSUN DATO", "DAL DHT22"
        else:
            riga1 = "TEMP %.1f C" % dht22.temperatura
            riga2 = "UMID %.1f %%" % dht22.umidita
        display.mostra_stato("AMBIENTE", icone.INGRANAGGIO, riga1, riga2,
                             sinistra="D ALTRI", destra="A ESCI")
    elif schermata == "LUCE":
        riga1 = riga2 = "--"
        if sensore_luce.lux is not None:
            riga1 = "%.1f" % sensore_luce.lux
        if sensore_luce.riferimento is not None:
            riga2 = "%.1f" % sensore_luce.riferimento
        display.mostra_stato("LUCE IN LUX", icone.INGRANAGGIO, "ORA  " + riga1, "RIF. " + riga2,
                             sinistra="D ALTRI", destra="A ESCI")
    elif schermata == "SOGLIE":
        display.mostra_stato("SOGLIE", icone.INGRANAGGIO,
                             "INATT. %d S" % (soglie.valore("timeout_inattivita_ms") // 1000),
                             "SIRENA %d S" % (soglie.valore("durata_sirena_ms") // 1000),
                             sinistra="B ALTRE", destra="A ESCI")
    elif schermata == "SOGLIE 2":
        display.mostra_stato("SOGLIE 2", icone.INGRANAGGIO,
                             "UMID. %.1f %%" % soglie.valore("umidita"),
                             "LUCE +%.1f" % soglie.valore("luce_lux"),
                             sinistra="B ALTRE", destra="A ESCI")
    elif stato == "APERTA":
        display.mostra_stato("APERTA", icone.LUCCHETTO_APERTO, "ACCESSO OK", "BENTORNATO")
    elif stato == "GUASTO":
        display.mostra_stato("GUASTO", icone.INGRANAGGIO, "CONTROLLA", "LA PORTA")
    elif stato == "ALLARME":
        display.mostra_stato("ALLARME", icone.AVVISO, causa_allarme, "DIGITA PIN")
    elif umidita_alta:
        display.mostra_stato("CHIUSA", icone.AVVISO, "UMIDITA", "ALTA %.0f %%" % dht22.umidita)
    else:
        display.mostra_stato("CHIUSA", icone.LUCCHETTO_CHIUSO, "DIGITA", "IL PIN")

#================ PROGRAMMA PRINCIPALE ================

print("InESPugnabile - passo 8: luce TSL2561")
print(soglie)

#Logo all'accensione. L'attesa e' fuori dal ciclo principale: succede una volta sola all'avvio.
display.mostra_logo()
time.sleep_ms(config.DURATA_LOGO_MS)

#Situazione di partenza dei tre sensori
for sensore in (hall, ir_oggetto, pir):
    sensore.aggiorna()
    stampa_sensore(sensore)
stato = stato_porta()
ultima_attivita = time.ticks_ms()
avvia_taratura(ultima_attivita)

try:
    while True:
        adesso = time.ticks_ms()
        #Ingressi
        tasto = tastierino.aggiorna(adesso)     #None se nessun tasto nuovo
        if tasto is not None:
            gestisci_tasto(tasto, adesso)
        comando = leggi_comando()               #None se nessun comando nuovo
        if comando is not None:
            gestisci_comando(comando)
        leggi_sensori(adesso)
        leggi_ambiente(adesso)
        controlla_umidita()
        controlla_luce(adesso)
        controlla_inattivita(adesso)
        #Uscite
        aggiorna_sirena(adesso)
        aggiorna_semaforo()
        aggiorna_display()
        semaforo.aggiorna(adesso)               #fa lampeggiare il LED quando serve
        buzzer.aggiorna(adesso)                 #passa alla nota successiva quando e' il momento
except KeyboardInterrupt:
    semaforo.spegni()
    buzzer.ferma()
    display.pulisci()
    print("Programma fermato")
