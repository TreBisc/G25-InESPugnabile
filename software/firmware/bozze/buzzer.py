#InESPugnabile - buzzer piezo
#Parte dalla classe BUZZER della prof (buzzer_prof.py): il suo play() aspetta con sleep_ms
#tra una nota e l'altra, quindi qui le note vengono suonate una alla volta da aggiorna(),
#senza bloccare il ciclo principale.

import time
from buzzer_prof import BUZZER, C6, E6, G6, C7, A4, E5

#================ SUONI DELLA CASSAFORTE ================
#Ogni suono e' una lista di (frequenza, durata in ms). Frequenza 0 = pausa, come nella prof.

SUONO_TASTO = [(2000, 30)]
SUONO_PIN_OK = [(C6, 100), (E6, 100), (G6, 100), (C7, 200)]
SUONO_PIN_ERRATO = [(A4, 250), (0, 80), (A4, 400)]
SUONO_CHIUSURA = [(G6, 100), (C6, 200)]
SUONO_GUASTO = [(E5, 150), (0, 150), (E5, 150), (0, 150), (E5, 150)]
SIRENA = [(2500, 300), (1500, 300)]

#================ BUZZER NON BLOCCANTE ================

class Buzzer(BUZZER):
    def __init__(self, pin=27, volume=512):
        super().__init__(pin)
        self.volume = volume        #duty usato per suonare (512 = circa 50%)
        self.suono = []
        self.indice = 0
        self.ripeti = False
        self.inizio_nota = 0

    def suona(self, suono, ripeti=False):
        #Avvia un suono; uno nuovo sostituisce quello in corso
        self.suono = suono
        self.indice = 0
        self.ripeti = ripeti
        self.avvia_nota(time.ticks_ms())

    def avvia_nota(self, adesso):
        frequenza = self.suono[self.indice][0]
        if frequenza == 0:
            self.pwm.duty(0)            #pausa
        else:
            self.pwm.freq(frequenza)
            self.pwm.duty(self.volume)
        self.inizio_nota = adesso

    def ferma(self):
        self.suono = []
        self.ripeti = False
        self.stop()                     #metodo della prof: duty a 0

    def sta_suonando(self):
        return len(self.suono) > 0

    def suona_sirena(self):
        if not (self.ripeti and self.suono is SIRENA):
            self.suona(SIRENA, ripeti=True)

    def aggiorna(self, adesso):
        if not self.suono:
            return
        durata = self.suono[self.indice][1]
        if time.ticks_diff(adesso, self.inizio_nota) < durata:
            return
        self.indice += 1
        if self.indice >= len(self.suono):
            if not self.ripeti:
                self.ferma()
                return
            self.indice = 0
        self.avvia_nota(adesso)
