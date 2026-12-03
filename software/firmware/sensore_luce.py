#InESPugnabile - sensore di luminosita' GY-2561 (TSL2561) su I2C (0x39)
#Il kit del corso non ha una classe per questo sensore: i registri sono presi dal datasheet.
#Il sensore ha due fotodiodi: canale 0 (luce visibile + infrarosso) e canale 1 (solo infrarosso).
#Dal rapporto tra i due si ricava la luce in lux.

import time
from componenti_base import ComponenteI2C

#================ REGISTRI DEL TSL2561 ================
COMANDO = 0x80          #bit "comando": va messo davanti a ogni indirizzo di registro
PAROLA = 0x20           #bit "word": si leggono 2 byte insieme, della stessa misura
REG_CONTROLLO = 0x00
REG_TEMPO = 0x01
REG_CANALE0 = 0x0C      #2 byte, prima il basso poi l'alto
REG_CANALE1 = 0x0E
ACCENDI = 0x03
GUADAGNO_16X_402MS = 0x12   #guadagno alto e misura lunga: adatti al caveau buio
FONDO_SCALA = 65535         #il canale e' saturo: c'e' piu' luce di quanta ne sappia misurare
LUX_MAX = 2000.0            #valore dato quando il sensore e' saturo

#================ SENSORE DI LUCE ================

class SensoreLuceTSL2561(ComponenteI2C):
    def __init__(self, i2c, indirizzo=0x39, intervallo=500):
        super().__init__(i2c, indirizzo)
        self.intervallo = intervallo        #una misura dura 402 ms: inutile leggere piu' spesso
        self.lux = None
        self.riferimento = None             #lux a riposo, misurati dopo la chiusura della porta
        self.funzionante = None             #None = non ancora provato
        self.avvia(time.ticks_ms())

    def avvia(self, adesso):
        #Accende il sensore e sceglie guadagno e durata della misura. Si rifa' dopo un errore:
        #se il modulo ha perso l'alimentazione riparte spento, e spento leggerebbe sempre buio
        self.lux = None
        self.ultima_lettura = adesso        #la prima misura e' pronta solo dopo 402 ms
        try:
            self.scrivi_registro(COMANDO | REG_CONTROLLO, ACCENDI)
            self.scrivi_registro(COMANDO | REG_TEMPO, GUADAGNO_16X_402MS)
            self.funzionante = True
        except OSError as errore:
            self.segnala_errore(errore)

    def segnala_errore(self, errore):
        if self.funzionante is not False:   #si stampa una volta sola, non a ogni tentativo
            print("Errore TSL2561:", errore)
        self.funzionante = False
        self.lux = None

    def leggi_canale(self, registro):
        dati = self.leggi_registri(COMANDO | PAROLA | registro, 2)
        return dati[0] | (dati[1] << 8)

    def calcola_lux(self, canale0, canale1):
        #Formula del datasheet (package T), valida per guadagno 16x e 402 ms
        if canale0 >= FONDO_SCALA or canale1 >= FONDO_SCALA:
            return LUX_MAX      #con i canali saturi la formula darebbe pochi lux in piena luce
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
        #Restituisce True solo quando c'e' una misura nuova
        if time.ticks_diff(adesso, self.ultima_lettura) < self.intervallo:
            return False
        if not self.funzionante:
            self.avvia(adesso)
            return False
        self.ultima_lettura = adesso
        try:
            canale0 = self.leggi_canale(REG_CANALE0)
            canale1 = self.leggi_canale(REG_CANALE1)
        except OSError as errore:
            self.segnala_errore(errore)
            return False
        self.lux = self.calcola_lux(canale0, canale1)
        return True

    def calibra(self):
        #La luce di adesso diventa il riferimento a riposo
        self.riferimento = self.lux

    def luce_entrata(self, margine):
        #True se c'e' piu' luce del riferimento, oltre il margine (la soglia arriva dal gestore)
        if self.lux is None or self.riferimento is None:
            return False
        return self.lux > self.riferimento + margine

    def __str__(self):
        if self.lux is None:
            return "Luce: --"
        return "Luce: %.1f lux" % self.lux
