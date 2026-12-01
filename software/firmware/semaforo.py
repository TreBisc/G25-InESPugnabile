#InESPugnabile - modulo semaforo LED (rosso, giallo, verde)
#Verde: aperta. Giallo fisso: in movimento. Giallo lampeggiante: problema meccanico.
#Rosso: chiusa. Rosso lampeggiante: allarme.

import time
from componenti_base import ComponenteDigitale

#================ LED SINGOLO ================

class LedStato(ComponenteDigitale):
    #Dal Mini project: scrive sul pin solo se lo stato cambia
    def __init__(self, pin):
        super().__init__(pin)
        self.acceso = False

    def imposta(self, acceso):
        if acceso != self.acceso:
            if acceso:
                self.accendi()
            else:
                self.spegni()
            self.acceso = acceso


#================ SEMAFORO ================

class Semaforo:
    SPENTO = None
    ROSSO = "ROSSO"
    GIALLO = "GIALLO"
    VERDE = "VERDE"

    def __init__(self, pin_rosso=26, pin_giallo=12, pin_verde=25, intervallo_lampeggio=400):
        self.led = {
            Semaforo.ROSSO: LedStato(pin_rosso),
            Semaforo.GIALLO: LedStato(pin_giallo),
            Semaforo.VERDE: LedStato(pin_verde),
        }
        self.colore = Semaforo.SPENTO
        self.lampeggia = False
        self.intervallo_lampeggio = intervallo_lampeggio
        self.ultimo_lampeggio = time.ticks_ms()
        self.fase_accesa = True

    def imposta(self, colore, lampeggia=False):
        #Cambia colore o modo solo se serve, cosi' il lampeggio non riparte da capo
        if colore == self.colore and lampeggia == self.lampeggia:
            return
        self.colore = colore
        self.lampeggia = lampeggia
        self.fase_accesa = True
        self.ultimo_lampeggio = time.ticks_ms()
        self.scrivi()

    def spegni(self):
        self.imposta(Semaforo.SPENTO)

    def scrivi(self):
        for nome, led in self.led.items():
            led.imposta(nome == self.colore and self.fase_accesa)

    def aggiorna(self, adesso):
        if not self.lampeggia or self.colore is None:
            return
        if time.ticks_diff(adesso, self.ultimo_lampeggio) >= self.intervallo_lampeggio:
            self.ultimo_lampeggio = adesso
            self.fase_accesa = not self.fase_accesa
            self.scrivi()

    def __str__(self):
        if self.colore is None:
            return "Semaforo: spento"
        return "Semaforo: %s%s" % (self.colore, " lampeggiante" if self.lampeggia else "")
