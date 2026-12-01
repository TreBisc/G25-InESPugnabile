#InESPugnabile - tastierino a membrana 4x4
#Scansione a matrice: 16 tasti con 8 fili (4 righe e 4 colonne). Ogni tasto, premuto,
#collega la sua riga con la sua colonna. Si porta bassa una riga alla volta e si leggono
#le colonne, che hanno il pull-up interno: a riposo valgono 1, un tasto premuto le porta a 0.

import time
from machine import Pin
from componenti_base import ComponenteDigitaleMultiplo

#================ TASTIERINO ================

class Tastierino4x4(ComponenteDigitaleMultiplo):
    TASTI = (
        ("1", "2", "3", "A"),
        ("4", "5", "6", "B"),
        ("7", "8", "9", "C"),
        ("*", "0", "#", "D"),
    )

    def __init__(self, pin_righe=(32, 33, 13, 5), pin_colonne=(14, 15, 2, 0), debounce=50):
        #Le righe sono uscite: le gestisce la classe base (come le bobine dello stepper)
        super().__init__(pin_righe)
        self.scrivi_pattern((1, 1, 1, 1))  #righe a riposo alte
        #Le colonne sono ingressi con pull-up: per questo non possono stare sui pin 34-39
        self.colonne = [Pin(numero, Pin.IN, Pin.PULL_UP) for numero in pin_colonne]
        self.debounce = debounce
        self.lettura_precedente = None
        self.tasto_stabile = None
        self.ultimo_cambiamento = time.ticks_ms()

    def scansiona(self):
        #Restituisce il tasto premuto in questo istante, oppure None
        premuto = None
        for r, riga in enumerate(self.pins):
            riga.off()                  #solo questa riga e' bassa
            for c, colonna in enumerate(self.colonne):
                if colonna.value() == 0:
                    premuto = Tastierino4x4.TASTI[r][c]
            riga.on()
            if premuto is not None:
                break
        return premuto

    def aggiorna(self, adesso):
        #Debounce come la classe Pulsante del Mini project:
        #restituisce il tasto una volta sola, quando la pressione e' stabile da "debounce" ms.
        #Tenendo premuto il tasto non si ripete; per ripeterlo va rilasciato.
        lettura = self.scansiona()
        if lettura != self.lettura_precedente:
            self.lettura_precedente = lettura
            self.ultimo_cambiamento = adesso

        if (lettura != self.tasto_stabile and
                time.ticks_diff(adesso, self.ultimo_cambiamento) >= self.debounce):
            self.tasto_stabile = lettura
            if lettura is not None:
                return lettura

        return None

    def __str__(self):
        return "Tastierino: %s" % (self.tasto_stabile if self.tasto_stabile else "nessun tasto")
