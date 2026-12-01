#InESPugnabile - porta del caveau: cerniera motorizzata + chiavistello
#Lo stepper da solo non sa dove si trova, quindi la posizione la danno i sensori:
#- sensore Hall: magnete appoggiato al telaio, la porta e' chiusa;
#- primo sensore IR: la porta e' arrivata aperta a 90 gradi.
#Il motore gira finche' il sensore giusto non scatta; se fa troppi passi senza
#che scatti, c'e' un problema meccanico (porta bloccata, oggetto in mezzo).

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

    def __init__(self, stepper, servo, hall, ir_porta,
                 angolo_sbloccato=0, angolo_bloccato=90, attesa_servo=600,
                 passi_apertura=1024, margine_passi=200, verso_apertura=1):
        self.stepper = stepper
        self.servo = servo
        self.hall = hall
        self.ir_porta = ir_porta
        self.angolo_sbloccato = angolo_sbloccato
        self.angolo_bloccato = angolo_bloccato
        self.attesa_servo = attesa_servo
        self.passi_massimi = passi_apertura + margine_passi
        self.verso_apertura = verso_apertura
        self.inizio_fase = time.ticks_ms()
        self.evento = None              #ultimo evento, letto e azzerato da Cassaforte

        #All'avvio la posizione si ricava dai sensori
        if self.hall.porta_chiusa():
            self.servo.imposta_angolo(self.angolo_bloccato)
            self.cambia_stato(Porta.BLOCCO)
        elif self.ir_porta.ostacolo():
            self.stato = Porta.APERTA
        else:
            #Ne' chiusa ne' tutta aperta: si aspetta un comando
            print("PORTA: posizione sconosciuta all'avvio")
            self.stato = Porta.GUASTO

    def cambia_stato(self, nuovo):
        self.stato = nuovo
        self.inizio_fase = time.ticks_ms()
        print("PORTA:", nuovo)

    def apri(self):
        if self.stato in (Porta.CHIUSA, Porta.GUASTO, Porta.CHIUSURA):
            self.stepper.ferma()
            self.servo.imposta_angolo(self.angolo_sbloccato)
            self.cambia_stato(Porta.SBLOCCO)
            return True
        return False

    def chiudi(self):
        if self.stato in (Porta.APERTA, Porta.GUASTO, Porta.APERTURA):
            self.servo.imposta_angolo(self.angolo_sbloccato)   #il chiavistello deve essere fuori
            self.stepper.ruota(-self.verso_apertura * self.passi_massimi)
            self.cambia_stato(Porta.CHIUSURA)
            return True
        return False

    def in_movimento(self):
        return self.stato in (Porta.SBLOCCO, Porta.APERTURA, Porta.CHIUSURA, Porta.BLOCCO)

    def guasto(self, motivo):
        self.stepper.ferma()
        self.evento = "GUASTO: " + motivo
        print("PORTA: GUASTO -", motivo)
        self.cambia_stato(Porta.GUASTO)

    def aggiorna(self, adesso):
        self.hall.aggiorna()
        self.ir_porta.aggiorna()
        self.stepper.aggiorna(adesso)
        trascorso = time.ticks_diff(adesso, self.inizio_fase)

        if self.stato == Porta.SBLOCCO:
            #Aspetta che il chiavistello sia uscito, poi apre
            if trascorso >= self.attesa_servo:
                self.stepper.ruota(self.verso_apertura * self.passi_massimi)
                self.cambia_stato(Porta.APERTURA)

        elif self.stato == Porta.APERTURA:
            if self.ir_porta.ostacolo():
                self.stepper.ferma()
                self.servo.rilascia()
                self.evento = "APERTA"
                self.cambia_stato(Porta.APERTA)
            elif self.stepper.arrivato():
                self.guasto("apertura incompleta")

        elif self.stato == Porta.CHIUSURA:
            if self.hall.porta_chiusa():
                #Solo con la porta davvero chiusa si blocca il chiavistello
                self.stepper.ferma()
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
