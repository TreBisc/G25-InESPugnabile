#InESPugnabile - logica della cassaforte
#Riceve tutti gli oggetti gia' creati in main.py e decide cosa fanno insieme:
#tastierino e PIN, porta, allarmi, display, semaforo, buzzer, risparmio energetico e MQTT.
#
#Tasti:  0-9 PIN   * cancella   # conferma (a porta aperta: chiude)
#        A info rete e sensori   C chiude la porta   B e D liberi
#Da rete (MQTT): "apri:<PIN>", "chiudi", "stato"

import time
import buzzer as suoni
from porta import Porta
from gestore_pin import GestorePIN
from semaforo import Semaforo

#================ CASSAFORTE ================

class Cassaforte:
    def __init__(self, porta, gestore_pin, allarmi, tastierino, display, semaforo, buzzer,
                 dht22, pir, ir_oggetto, rete=None,
                 timeout_inattivita=30000, soglia_umidita=70.0, durata_messaggio=2000,
                 intervallo_pubblicazione=5000, topic_stato="", topic_eventi=""):
        self.porta = porta
        self.pin = gestore_pin
        self.allarmi = allarmi
        self.tastierino = tastierino
        self.display = display
        self.semaforo = semaforo
        self.buzzer = buzzer
        self.dht22 = dht22
        self.pir = pir
        self.ir_oggetto = ir_oggetto
        self.rete = rete
        self.timeout_inattivita = timeout_inattivita
        self.soglia_umidita = soglia_umidita
        self.durata_messaggio = durata_messaggio
        self.intervallo_pubblicazione = intervallo_pubblicazione
        self.topic_stato = topic_stato
        self.topic_eventi = topic_eventi

        self.sveglio = True
        self.ultima_attivita = time.ticks_ms()
        self.messaggio = None           #messaggio temporaneo sul display
        self.fine_messaggio = 0
        self.ultima_pubblicazione = None
        #La sorveglianza parte con l'evento "CHIUSA" della porta (anche all'avvio)

    #================ FUNZIONI DI SUPPORTO ================

    def sveglia(self, adesso):
        #Movimento davanti, tasto premuto o evento: display e semaforo si riaccendono
        self.ultima_attivita = adesso
        if not self.sveglio:
            self.sveglio = True
            self.display.accendi()
            print("CASSAFORTE: sveglia")

    def mostra_messaggio(self, testo, adesso):
        self.messaggio = testo
        self.fine_messaggio = time.ticks_add(adesso, self.durata_messaggio)

    def evento(self, testo):
        #Gli eventi vanno sempre pubblicati, anche se uguali al precedente
        print("EVENTO:", testo)
        if self.rete is not None:
            self.rete.pubblica(self.topic_eventi, {"evento": testo}, solo_se_cambiato=False)

    #================ TASTIERINO ================

    def gestisci_tasto(self, tasto, adesso):
        self.sveglia(adesso)
        self.buzzer.suona(suoni.SUONO_TASTO)

        if self.pin.bloccato():
            self.mostra_messaggio("Attendi %d s" % self.pin.secondi_blocco(adesso), adesso)
            return

        if tasto == "A":
            self.mostra_messaggio(self.testo_info(), adesso)
        elif tasto == "C" or (tasto == "#" and self.porta.stato == Porta.APERTA):
            self.richiedi_chiusura(adesso)
        elif tasto == "*":
            self.pin.cancella()
        elif tasto == "#":
            self.conferma_pin(adesso)
        elif tasto in "0123456789":
            if self.porta.stato in (Porta.CHIUSA, Porta.GUASTO) or self.allarmi.attivo():
                self.pin.aggiungi(tasto)
        else:
            print("Tasto", tasto, "non usato")

    def conferma_pin(self, adesso, codice=None, origine="TASTIERINO"):
        #codice=None: PIN digitato sul tastierino; altrimenti PIN arrivato via MQTT
        risultato = self.pin.conferma(codice)

        if risultato == GestorePIN.OK:
            self.buzzer.suona(suoni.SUONO_PIN_OK)
            if self.allarmi.attivo():
                #Con l'allarme acceso il PIN giusto spegne solo l'allarme: la porta resta chiusa
                self.allarmi.disattiva()
                self.mostra_messaggio("Allarme spento", adesso)
                self.evento("ALLARME SPENTO DA " + origine)
                if self.porta.stato == Porta.CHIUSA:
                    #La cassaforte potrebbe essere stata spostata: nuovo riferimento
                    self.allarmi.attiva_sorveglianza()
            elif self.porta.apri():
                self.allarmi.disattiva_sorveglianza()
                self.mostra_messaggio("PIN corretto", adesso)
                self.evento("APERTURA DA " + origine)
            elif self.porta.stato in (Porta.CHIUSA, Porta.GUASTO):
                #Posizione della porta sconosciuta: chiudendola si ritrova lo zero
                self.mostra_messaggio("Chiudi prima (C)", adesso)
                self.evento("APERTURA RIFIUTATA: PRIMA CHIUDERE LA PORTA")

        elif risultato == GestorePIN.ERRATO:
            self.buzzer.suona(suoni.SUONO_PIN_ERRATO)
            self.mostra_messaggio("PIN errato (%d)" % self.pin.tentativi_rimasti, adesso)
            self.evento("PIN ERRATO DA " + origine)

        elif risultato == GestorePIN.BLOCCATO:
            self.buzzer.suona(suoni.SUONO_PIN_ERRATO)
            self.mostra_messaggio("Troppi errori", adesso)
            self.allarmi.attiva("PIN")
            self.evento("TROPPI PIN ERRATI DA " + origine)

    def richiedi_chiusura(self, adesso):
        if self.porta.chiudi():
            self.pin.cancella()
            self.buzzer.suona(suoni.SUONO_CHIUSURA)
            self.evento("CHIUSURA")
        elif self.porta.stato == Porta.CHIUSA:
            self.mostra_messaggio("Gia' chiusa", adesso)
        else:
            self.mostra_messaggio("Attendi...", adesso)

    #================ COMANDI MQTT ================

    def gestisci_comando(self, comando, adesso):
        #Comandi da remoto:
        #  "apri:1234"  apre (o spegne l'allarme) se il PIN e' giusto: il broker e' pubblico,
        #               quindi senza PIN chiunque potrebbe aprire. Gli errori contano come al tastierino.
        #  "chiudi"     chiude la porta
        #  "stato"      pubblica subito lo stato
        if comando.startswith("apri:"):
            self.sveglia(adesso)
            if self.pin.bloccato():
                self.evento("APERTURA RIFIUTATA: TASTIERINO BLOCCATO")
            else:
                self.conferma_pin(adesso, comando[5:], "RETE")
        elif comando == "chiudi":
            self.richiedi_chiusura(adesso)
        elif comando == "stato":
            self.ultima_pubblicazione = None    #forza la pubblicazione
        else:
            print("Comando sconosciuto:", comando)

    #================ USCITE ================

    def aggiorna_semaforo(self):
        if self.allarmi.attivo():
            self.semaforo.imposta(Semaforo.ROSSO, lampeggia=True)
        elif not self.sveglio:
            self.semaforo.spegni()
        elif self.porta.stato == Porta.GUASTO:
            self.semaforo.imposta(Semaforo.GIALLO, lampeggia=True)
        elif self.porta.in_movimento():
            self.semaforo.imposta(Semaforo.GIALLO)
        elif self.porta.stato == Porta.APERTA:
            self.semaforo.imposta(Semaforo.VERDE)
        else:
            self.semaforo.imposta(Semaforo.ROSSO)

    def aggiorna_buzzer(self, adesso):
        if self.allarmi.sirena_attiva(adesso):
            self.buzzer.suona_sirena()
        elif self.buzzer.ripeti:
            #Sirena finita (PIN giusto o tempo scaduto): l'allarme resta visibile
            self.buzzer.ferma()

    def testo_stato_porta(self):
        testi = {
            Porta.CHIUSA: "Caveau chiuso",
            Porta.SBLOCCO: "Sblocco...",
            Porta.APERTURA: "Apertura...",
            Porta.APERTA: "Caveau aperto",
            Porta.CHIUSURA: "Chiusura...",
            Porta.BLOCCO: "Blocco...",
            Porta.GUASTO: "Problema porta",
        }
        return testi.get(self.porta.stato, self.porta.stato)

    def testo_ambiente(self):
        if self.dht22.temperatura is None:
            return "T --  U --"
        return "T{:.1f}C U{:.0f}%".format(self.dht22.temperatura, self.dht22.umidita)

    def testo_info(self):
        rete = "Rete OK" if (self.rete is not None and self.rete.collegato) else "Offline"
        lux = self.allarmi.sensore_luce.lux
        if lux is None:
            return rete
        return "%s %.0flx" % (rete, lux)

    def aggiorna_display(self, adesso):
        if not self.sveglio:
            return

        #Riga 3: PIN, tentativi o messaggio temporaneo
        if self.messaggio is not None and time.ticks_diff(adesso, self.fine_messaggio) < 0:
            riga_pin = self.messaggio
        else:
            self.messaggio = None
            if self.pin.bloccato():
                riga_pin = "Bloccato %d s" % self.pin.secondi_blocco(adesso)
            elif self.porta.stato == Porta.APERTA:
                riga_pin = "C/# per chiudere"
            elif self.pin.inserito:
                riga_pin = "PIN: " + self.pin.mascherato()
            elif self.pin.tentativi_rimasti < self.pin.tentativi_max:
                riga_pin = "Tentativi: %d" % self.pin.tentativi_rimasti
            else:
                riga_pin = "Inserisci PIN"

        riga_oggetto = "Caveau: " + ("pieno" if self.ir_oggetto.stato else "vuoto")

        #Ultima riga: allarme, avviso umidita' o stato normale
        if self.allarmi.attivo():
            riga_stato = self.allarmi.testo_display()
        elif self.dht22.umidita is not None and self.dht22.umidita > self.soglia_umidita:
            riga_stato = "Umidita' alta!"
        else:
            riga_stato = "Sistema OK"

        self.display.mostra((
            "InESPugnabile",
            self.testo_stato_porta(),
            riga_pin,
            self.testo_ambiente(),
            riga_oggetto,
            riga_stato,
        ))

    def pubblica_stato(self, adesso):
        if self.rete is None:
            return
        if (self.ultima_pubblicazione is not None and
                time.ticks_diff(adesso, self.ultima_pubblicazione) < self.intervallo_pubblicazione):
            return
        self.ultima_pubblicazione = adesso
        self.rete.pubblica(self.topic_stato, {
            "porta": self.porta.stato,
            "allarme": self.allarmi.causa,
            "temperatura": self.dht22.temperatura,
            "umidita": self.dht22.umidita,
            "lux": self.allarmi.sensore_luce.lux,
            "oggetto": self.ir_oggetto.stato,
            "tentativi": self.pin.tentativi_rimasti,
            "bloccato": self.pin.bloccato(),
        })

    #================ CICLO ================

    def aggiorna(self, adesso):
        #Ingressi
        tasto = self.tastierino.aggiorna(adesso)
        if tasto is not None:
            self.gestisci_tasto(tasto, adesso)

        self.pir.aggiorna()
        if self.pir.movimento():
            self.sveglia(adesso)
        self.ir_oggetto.aggiorna()
        self.dht22.leggi(adesso)

        if self.pin.aggiorna(adesso):
            self.mostra_messaggio("PIN sbloccato", adesso)

        #Porta
        self.porta.aggiorna(adesso)
        evento_porta = self.porta.leggi_evento()
        if evento_porta is not None:
            self.sveglia(adesso)
            self.evento(evento_porta)
            if evento_porta == "CHIUSA":
                self.allarmi.attiva_sorveglianza()
            elif evento_porta.startswith("GUASTO"):
                self.buzzer.suona(suoni.SUONO_GUASTO)

        #Allarmi
        self.allarmi.aggiorna(adesso)
        if self.allarmi.nuovo_allarme:
            self.sveglia(adesso)
            self.evento("ALLARME " + self.allarmi.causa)

        #Rete
        if self.rete is not None:
            self.rete.aggiorna(adesso)
            comando = self.rete.leggi_comando()
            if comando is not None:
                self.gestisci_comando(comando, adesso)

        #Risparmio energetico: si spegne solo se nulla si muove e non ci sono allarmi
        if (self.sveglio and not self.allarmi.attivo() and not self.porta.in_movimento() and
                time.ticks_diff(adesso, self.ultima_attivita) >= self.timeout_inattivita):
            self.sveglio = False
            self.pin.cancella()
            self.display.spegni()
            print("CASSAFORTE: riposo")

        #Uscite
        self.aggiorna_semaforo()
        self.semaforo.aggiorna(adesso)
        self.aggiorna_buzzer(adesso)
        self.buzzer.aggiorna(adesso)
        self.aggiorna_display(adesso)
        self.pubblica_stato(adesso)

    def __str__(self):
        return "[%s] %s | %s | %s" % (self.porta.stato,
                                      self.allarmi.causa or "nessun allarme",
                                      self.dht22, self.semaforo)
