#InESPugnabile - porta del caveau: cerniera motorizzata + chiavistello
#Lo stepper da solo non sa dove si trova: lo zero glielo da' il sensore Hall,
#che sente il magnete quando la porta e' chiusa.
#- Apertura: si contano i passi a partire dallo zero (1024 = 90 gradi). Se dopo
#  margine_passi il magnete e' ancora li', la porta non si sta muovendo: guasto.
#- Chiusura: il motore gira finche' il Hall non scatta. Se fa troppi passi senza
#  che scatti, c'e' un problema meccanico (porta bloccata, oggetto in mezzo).
#- Accosto: il Hall sente il magnete un po' prima che la porta sia a filo, quindi si
#  fanno ancora passi_accosto passi, qualcuno piu' del necessario: la battuta stampata
#  nella cornice ferma la porta a filo. Solo li' il chiavistello entra nel riscontro,
#  e quel punto diventa lo zero.
#Se lo zero non e' noto (accensione a porta aperta, guasto, porta forzata) non si apre:
#la porta potrebbe spingere contro il telaio. Prima si chiude, e chiudendo si ritrova lo zero.
#Limite: una porta che si blocca a meta' apertura risulta comunque aperta.

import time

#================ PORTA ================

class Porta:
    CHIUSA = "CHIUSA"
    SBLOCCO = "SBLOCCO"         #il servo apre il chiavistello
    APERTURA = "APERTURA"       #lo stepper apre la porta
    APERTA = "APERTA"
    CHIUSURA = "CHIUSURA"       #lo stepper chiude la porta
    BLOCCO = "BLOCCO"           #il servo chiude il chiavistello
    GUASTO = "GUASTO"

    def __init__(self, stepper, servo, hall,
                 angolo_sbloccato=0, angolo_bloccato=90, attesa_servo=600,
                 passi_apertura=1024, margine_passi=200, verso_apertura=1,
                 passi_accosto=60):
        self.stepper = stepper
        self.servo = servo
        self.hall = hall
        self.angolo_sbloccato = angolo_sbloccato
        self.angolo_bloccato = angolo_bloccato
        self.attesa_servo = attesa_servo
        self.passi_apertura = passi_apertura
        self.margine_passi = margine_passi
        self.passi_massimi = passi_apertura + margine_passi     #limite della chiusura
        self.verso_apertura = verso_apertura
        self.passi_accosto = passi_accosto
        self.accosto = False            #True mentre fa gli ultimi passi della chiusura
        self.inizio_fase = time.ticks_ms()
        self.evento = None              #ultimo evento, letto e azzerato da Cassaforte

        self.posizione_nota = False     #True quando i passi si contano da uno zero sicuro

        #All'avvio solo il Hall sa dirci qualcosa: porta chiusa oppure no
        if self.hall.porta_chiusa():
            self.azzera_posizione()
            self.servo.imposta_angolo(self.angolo_bloccato)
            self.cambia_stato(Porta.BLOCCO)
        else:
            #Non e' chiusa, ma non si sa quanto e' aperta: si aspetta il comando di chiusura
            print("PORTA: posizione sconosciuta all'avvio")
            self.stato = Porta.GUASTO

    def cambia_stato(self, nuovo):
        self.stato = nuovo
        self.inizio_fase = time.ticks_ms()
        print("PORTA:", nuovo)

    def azzera_posizione(self):
        #La porta e' chiusa, a filo: da qui si contano i passi
        self.stepper.azzera()
        self.posizione_nota = True

    def apri(self):
        if self.stato not in (Porta.CHIUSA, Porta.GUASTO, Porta.CHIUSURA):
            return False

        if self.hall.porta_chiusa():
            #Durante la chiusura no: il magnete si sente ma la porta non e' ancora a filo
            if self.stato != Porta.CHIUSURA:
                self.azzera_posizione()
        elif self.stato == Porta.CHIUSA:
            #Doveva essere chiusa ma il magnete non c'e': qualcuno l'ha forzata
            self.posizione_nota = False

        if not self.posizione_nota:
            print("PORTA: posizione sconosciuta, prima va chiusa")
            return False

        self.stepper.ferma()
        self.servo.imposta_angolo(self.angolo_sbloccato)
        self.cambia_stato(Porta.SBLOCCO)
        return True

    def chiudi(self):
        forzata = self.stato == Porta.CHIUSA and not self.hall.porta_chiusa()
        if self.stato in (Porta.APERTA, Porta.GUASTO, Porta.APERTURA) or forzata:
            self.servo.imposta_angolo(self.angolo_sbloccato)   #il chiavistello deve essere fuori
            self.accosto = False
            self.stepper.ruota(-self.verso_apertura * self.passi_massimi)
            self.cambia_stato(Porta.CHIUSURA)
            return True
        return False

    def in_movimento(self):
        return self.stato in (Porta.SBLOCCO, Porta.APERTURA, Porta.CHIUSURA, Porta.BLOCCO)

    def guasto(self, motivo):
        self.stepper.ferma()
        self.posizione_nota = False     #il motore puo' aver perso dei passi
        self.evento = "GUASTO: " + motivo
        print("PORTA: GUASTO -", motivo)
        self.cambia_stato(Porta.GUASTO)

    def aggiorna(self, adesso):
        self.hall.aggiorna()
        self.stepper.aggiorna(adesso)
        trascorso = time.ticks_diff(adesso, self.inizio_fase)

        if self.stato == Porta.SBLOCCO:
            #Aspetta che il chiavistello sia uscito, poi apre
            if trascorso >= self.attesa_servo:
                self.stepper.vai_a(self.verso_apertura * self.passi_apertura)
                self.cambia_stato(Porta.APERTURA)

        elif self.stato == Porta.APERTURA:
            if self.hall.porta_chiusa() and abs(self.stepper.posizione) >= self.margine_passi:
                #Il motore gira ma il magnete e' ancora li': chiavistello o porta bloccati
                self.guasto("la porta non si apre")
            elif self.stepper.arrivato():
                self.servo.rilascia()
                self.evento = "APERTA"
                self.cambia_stato(Porta.APERTA)

        elif self.stato == Porta.CHIUSURA:
            if self.hall.porta_chiusa() and not self.accosto:
                #Il magnete si sente: ultimi passi per portare la porta a filo
                self.accosto = True
                self.stepper.ruota(-self.verso_apertura * self.passi_accosto)
            elif self.hall.porta_chiusa() and self.stepper.arrivato():
                #Solo con la porta davvero chiusa si blocca il chiavistello
                self.stepper.ferma()
                self.azzera_posizione()
                self.servo.imposta_angolo(self.angolo_bloccato)
                self.cambia_stato(Porta.BLOCCO)
            elif self.stepper.arrivato():
                self.guasto("chiusura incompleta")

        elif self.stato == Porta.BLOCCO:
            if trascorso >= self.attesa_servo:
                self.servo.rilascia()
                self.evento = "CHIUSA"
                self.cambia_stato(Porta.CHIUSA)

    def leggi_evento(self):
        evento = self.evento
        self.evento = None
        return evento

    def __str__(self):
        return "Porta: %s" % self.stato
