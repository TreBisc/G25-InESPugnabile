#InESPugnabile - buzzer piezo
#Parte dalla classe BUZZER della prof (laboratorio/Codice Python (prof)/8.buzzer.py):
#stesso PWM con duty a 0 all'avvio, stesse note, frequenza 0 = pausa.
#La differenza: il play() della prof aspetta con sleep_ms tra una nota e l'altra e blocca la scheda,
#qui invece le note si suonano una alla volta da aggiorna(), senza fermare il ciclo principale.

import time
from componenti_base import ComponentePWM

#================ NOTE (dalla tabella della prof) ================

A4 = 440
E5 = 659
C6 = 1047
E6 = 1319
G6 = 1568
C7 = 2093

#================ SUONI DELLA CASSAFORTE ================
#Ogni suono e' una lista di (frequenza, durata in ms). Frequenza 0 = pausa, come nella prof.

SUONO_TASTO = [(2000, 30)]
SUONO_PIN_OK = [(C6, 100), (E6, 100), (G6, 100), (C7, 200)]
SUONO_PIN_ERRATO = [(A4, 250), (0, 80), (A4, 400)]
SUONO_CHIUSURA = [(G6, 100), (C6, 200)]
SUONO_GUASTO = [(E5, 150), (0, 150), (E5, 150), (0, 150), (E5, 150)]
SIRENA = [(2500, 300), (1500, 300)]

#================ BUZZER NON BLOCCANTE ================

class Buzzer(ComponentePWM):
    def __init__(self, pin=27, volume=512):
        super().__init__(pin, 1000)     #come la prof: PWM sul pin e duty a 0, cioe' spento
        self.volume = volume            #duty usato per suonare (512 = circa 50%)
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
        #Una sola nota del for del play() della prof
        frequenza = self.suono[self.indice][0]
        if frequenza == 0:
            self.pwm.duty(0)            #pausa
        else:
            self.pwm.freq(frequenza)
            self.pwm.duty(self.volume)
        self.inizio_nota = adesso

    def ferma(self):
        #Come lo stop() della prof, e in piu' dimentica il suono in corso
        self.suono = []
        self.ripeti = False
        self.pwm.duty(0)

    def sta_suonando(self):
        return len(self.suono) > 0

    def suona_sirena(self):
        #Se la sirena sta gia' suonando non la fa ripartire da capo
        if not (self.ripeti and self.suono is SIRENA):
            self.suona(SIRENA, ripeti=True)

    def aggiorna(self, adesso):
        #Al posto dello sleep_ms della prof: si passa alla nota dopo solo quando la durata e' passata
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

    def __str__(self):
        if not self.suono:
            return "Buzzer: muto"
        return "Buzzer: nota %d di %d%s" % (self.indice + 1, len(self.suono), " (ripete)" if self.ripeti else "")
