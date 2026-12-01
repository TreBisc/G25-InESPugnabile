#InESPugnabile - accelerometro e giroscopio GY-521 (MPU-6050) su I2C (0x68)
#Serve a capire se la cassaforte viene sollevata, inclinata o scossa.
#Quando la porta si chiude si salva l'accelerazione "a riposo" (la gravita');
#se poi la misura si allontana troppo da quella, qualcuno sta muovendo la cassaforte.

import time
import math
from componenti_base import ComponenteI2C

#================ REGISTRI DELL'MPU-6050 ================
REG_ALIMENTAZIONE = 0x6B    #a 0 sveglia il sensore (all'accensione dorme)
REG_ACCEL = 0x3B            #6 byte: X, Y, Z, ognuno su 16 bit con segno, prima il byte alto
LSB_PER_G = 16384           #fondo scala di default +-2 g

#================ ACCELEROMETRO ================

class AccelerometroMPU6050(ComponenteI2C):
    def __init__(self, i2c, indirizzo=0x68, intervallo=100, soglia_g=0.15, letture_allarme=3):
        super().__init__(i2c, indirizzo)
        self.intervallo = intervallo
        self.soglia_g = soglia_g
        self.letture_allarme = letture_allarme
        self.ultima_lettura = None
        self.accelerazione = None       #(x, y, z) in g
        self.riferimento = None         #accelerazione a riposo salvata da calibra()
        self.letture_sopra_soglia = 0
        self.funzionante = False
        try:
            self.scrivi_registro(REG_ALIMENTAZIONE, 0)
            self.funzionante = True
        except OSError as errore:
            print("Errore MPU-6050:", errore)

    def converti(self, alto, basso):
        #Due byte -> intero a 16 bit con segno (complemento a due)
        valore = (alto << 8) | basso
        if valore >= 32768:
            valore -= 65536
        return valore / LSB_PER_G

    def leggi(self, adesso):
        if not self.funzionante:
            return False
        if (self.ultima_lettura is not None and
                time.ticks_diff(adesso, self.ultima_lettura) < self.intervallo):
            return False
        self.ultima_lettura = adesso
        try:
            dati = self.leggi_registri(REG_ACCEL, 6)
            self.accelerazione = (self.converti(dati[0], dati[1]),
                                  self.converti(dati[2], dati[3]),
                                  self.converti(dati[4], dati[5]))
            return True
        except OSError as errore:
            print("Errore lettura MPU-6050:", errore)
            return False

    def calibra(self):
        #Da chiamare a cassaforte ferma, appena chiusa
        self.riferimento = self.accelerazione
        self.letture_sopra_soglia = 0

    def scostamento(self):
        #Distanza in g tra la misura attuale e quella a riposo
        if self.accelerazione is None or self.riferimento is None:
            return 0.0
        dx = self.accelerazione[0] - self.riferimento[0]
        dy = self.accelerazione[1] - self.riferimento[1]
        dz = self.accelerazione[2] - self.riferimento[2]
        return math.sqrt(dx * dx + dy * dy + dz * dz)

    def mossa(self):
        #True solo dopo alcune letture consecutive sopra soglia: un urto singolo non basta
        if self.scostamento() > self.soglia_g:
            self.letture_sopra_soglia += 1
        else:
            self.letture_sopra_soglia = 0
        return self.letture_sopra_soglia >= self.letture_allarme

    def __str__(self):
        if self.accelerazione is None:
            return "Accel: --"
        return "Accel: %.2f %.2f %.2f g" % self.accelerazione
