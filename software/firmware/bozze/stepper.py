#InESPugnabile - motore passo-passo 28BYJ-48 con driver ULN2003 (asse della cerniera)
#Sequenza half-step della prof (step_motor.py), un passo per chiamata come nel Mini project.
#4096 mezzi passi = un giro completo dell'albero.

import time
from componenti_base import ComponenteDigitaleMultiplo

#================ STEPPER ================

class Stepper28BYJ48(ComponenteDigitaleMultiplo):
    #Half-step (mezzo passo): alterna 1 bobina e 2 bobine. Colonne: IN1, IN2, IN3, IN4
    SEQUENZA = (
        (1, 0, 0, 0),
        (1, 1, 0, 0),
        (0, 1, 0, 0),
        (0, 1, 1, 0),
        (0, 0, 1, 0),
        (0, 0, 1, 1),
        (0, 0, 0, 1),
        (1, 0, 0, 1),
    )
    PASSI_GIRO = 4096

    def __init__(self, pin1=16, pin2=17, pin3=19, pin4=23, intervallo=5):
        super().__init__((pin1, pin2, pin3, pin4))
        self.posizione = 0
        self.destinazione = 0
        self.indice_sequenza = 0
        self.intervallo = intervallo
        self.ultimo_passo = time.ticks_ms()

    def vai_a(self, posizione):
        self.destinazione = posizione

    def ruota(self, passi):
        #passi > 0 in un verso, passi < 0 nell'altro (relativo a dove si trova ora)
        self.destinazione = self.posizione + passi

    def ferma(self):
        #Si ferma dove si trova e toglie corrente alle bobine
        self.destinazione = self.posizione
        self.spegni_tutti()

    def azzera(self):
        #Il punto in cui si trova ora diventa la posizione 0
        self.posizione = 0
        self.destinazione = 0

    def arrivato(self):
        return self.posizione == self.destinazione

    def aggiorna(self, adesso):
        if self.arrivato():
            return
        if time.ticks_diff(adesso, self.ultimo_passo) < self.intervallo:
            return

        if self.destinazione > self.posizione:
            self.indice_sequenza = (self.indice_sequenza + 1) % 8
            self.posizione += 1
        else:
            self.indice_sequenza = (self.indice_sequenza - 1) % 8
            self.posizione -= 1

        self.scrivi_pattern(Stepper28BYJ48.SEQUENZA[self.indice_sequenza])
        self.ultimo_passo = adesso

        if self.arrivato():
            #Bobine spente da fermo: con la batteria 9V e' fondamentale
            self.spegni_tutti()

    def __str__(self):
        return "Stepper: %d" % self.posizione
