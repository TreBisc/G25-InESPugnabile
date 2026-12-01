#InESPugnabile - sensore di luminosita' GY-2561 (TSL2561) su I2C (0x39)
#Il kit del corso non ha una classe per questo sensore: i registri sono presi dal datasheet.
#Il sensore ha due fotodiodi: canale 0 (luce visibile + infrarosso) e canale 1 (solo infrarosso).
#Dal rapporto tra i due si ricava la luce in lux.

import time
from componenti_base import ComponenteI2C

#================ REGISTRI DEL TSL2561 ================
COMANDO = 0x80          #bit "comando": va messo davanti a ogni indirizzo di registro
REG_CONTROLLO = 0x00
REG_TEMPO = 0x01
REG_CANALE0 = 0x0C      #2 byte, prima il basso poi l'alto
REG_CANALE1 = 0x0E
ACCENDI = 0x03
SPEGNI = 0x00
GUADAGNO_16X_402MS = 0x12   #guadagno alto e misura lunga: adatti al caveau buio

#================ SENSORE DI LUCE ================

class SensoreLuceTSL2561(ComponenteI2C):
    def __init__(self, i2c, indirizzo=0x39, intervallo=500):
        super().__init__(i2c, indirizzo)
        self.intervallo = intervallo        #una misura dura 402 ms: inutile leggere piu' spesso
        self.ultima_lettura = None
        self.lux = None
        self.funzionante = False
        try:
            self.scrivi_registro(COMANDO | REG_CONTROLLO, ACCENDI)
            self.scrivi_registro(COMANDO | REG_TEMPO, GUADAGNO_16X_402MS)
            self.funzionante = True
        except OSError as errore:
            print("Errore TSL2561:", errore)

    def leggi_canale(self, registro):
        dati = self.leggi_registri(COMANDO | registro, 2)
        return dati[0] | (dati[1] << 8)

    def calcola_lux(self, canale0, canale1):
        #Formula del datasheet (package T), valida per guadagno 16x e 402 ms
        if canale0 == 0:
            return 0.0
        rapporto = canale1 / canale0
        if rapporto <= 0.50:
            lux = 0.0304 * canale0 - 0.062 * canale0 * (rapporto ** 1.4)
        elif rapporto <= 0.61:
            lux = 0.0224 * canale0 - 0.031 * canale1
        elif rapporto <= 0.80:
            lux = 0.0128 * canale0 - 0.0153 * canale1
        elif rapporto <= 1.30:
            lux = 0.00146 * canale0 - 0.00112 * canale1
        else:
            lux = 0.0
        return max(lux, 0.0)

    def leggi(self, adesso):
        if not self.funzionante:
            return False
        if (self.ultima_lettura is not None and
                time.ticks_diff(adesso, self.ultima_lettura) < self.intervallo):
            return False
        self.ultima_lettura = adesso
        try:
            canale0 = self.leggi_canale(REG_CANALE0)
            canale1 = self.leggi_canale(REG_CANALE1)
            self.lux = self.calcola_lux(canale0, canale1)
            return True
        except OSError as errore:
            print("Errore lettura TSL2561:", errore)
            return False

    def __str__(self):
        if self.lux is None:
            return "Luce: --"
        return "Luce: %.1f lux" % self.lux
