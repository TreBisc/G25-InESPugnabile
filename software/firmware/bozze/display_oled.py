#InESPugnabile - display OLED 0,96" SSD1306 128x64 su I2C (0x3C)
#Usa il driver ssd1306.py della prof. Font 8x8: 16 caratteri per riga.

import ssd1306
from componenti_base import ComponenteI2C

#================ DISPLAY ================

class DisplayOLED(ComponenteI2C):
    LARGHEZZA = 128
    ALTEZZA = 64
    CARATTERI_RIGA = 16
    #Righe di testo alle stesse altezze del Mini project
    Y_RIGHE = (0, 12, 22, 32, 42, 54)

    def __init__(self, i2c, indirizzo=0x3C):
        super().__init__(i2c, indirizzo)
        self.display = ssd1306.SSD1306_I2C(DisplayOLED.LARGHEZZA, DisplayOLED.ALTEZZA,
                                           i2c, addr=indirizzo)
        self.acceso = True
        self.righe_mostrate = None
        self.pulisci()

    def pulisci(self):
        self.display.fill(0)
        self.display.show()
        self.righe_mostrate = None

    def mostra(self, righe):
        #Ridisegna solo se il testo e' cambiato: show() su I2C costa qualche ms
        righe = tuple(righe)
        if righe == self.righe_mostrate or not self.acceso:
            return
        self.righe_mostrate = righe
        self.display.fill(0)
        for y, testo in zip(DisplayOLED.Y_RIGHE, righe):
            if testo:
                self.display.text(testo[:DisplayOLED.CARATTERI_RIGA], 0, y)
        #Linea sotto il titolo
        self.display.hline(0, 9, DisplayOLED.LARGHEZZA, 1)
        self.display.show()

    def accendi(self):
        if not self.acceso:
            self.display.poweron()
            self.acceso = True
            self.righe_mostrate = None      #forza il ridisegno

    def spegni(self):
        #Display spento quando nessuno e' davanti alla cassaforte: risparmia batteria
        if self.acceso:
            self.display.poweroff()
            self.acceso = False
