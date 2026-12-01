#InESPugnabile - tastierino a membrana 4x4
#Scansione a matrice: si porta bassa una riga alla volta e si leggono le colonne,
#che hanno il pull-up interno (a riposo valgono 1, il tasto premuto le porta a 0).

import time
from machine import Pin

#================ TASTIERINO ================

class Tastierino4x4:
    TASTI = (
        ("1", "2", "3", "A"),
        ("4", "5", "6", "B"),
        ("7", "8", "9", "C"),
        ("*", "0", "#", "D"),
    )

    def __init__(self, pin_righe=(32, 33, 13, 5), pin_colonne=(14, 15, 2, 0), debounce=40):
        self.righe = [Pin(numero, Pin.OUT) for numero in pin_righe]
        self.colonne = [Pin(numero, Pin.IN, Pin.PULL_UP) for numero in pin_colonne]
        for riga in self.righe:
            riga.on()                   #righe a riposo alte
        self.debounce = debounce
        self.lettura_precedente = None
        self.tasto_stabile = None
        self.ultimo_cambiamento = time.ticks_ms()

    def scansiona(self):
        #Restituisce il tasto premuto in questo istante, oppure None
        premuto = None
        for r, riga in enumerate(self.righe):
            riga.off()
            for c, colonna in enumerate(self.colonne):
                if colonna.value() == 0:
                    premuto = Tastierino4x4.TASTI[r][c]
            riga.on()
            if premuto is not None:
                break
        return premuto

    def aggiorna(self, adesso):
        #Debounce come la classe Pulsante del Mini project:
        #restituisce il tasto una volta sola, quando la pressione e' stabile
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
