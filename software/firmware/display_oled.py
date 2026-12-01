#InESPugnabile - display OLED 0,96" SSD1306 128x64 su I2C (0x3C)
#Usa il driver ssd1306.py della prof (libreria, invariata). Font della scheda 8x8: 16 caratteri per riga.
#
#Layout ispirato al design system (brand/BRAND.md), uguale per tutte le schermate:
#
#   y  0-11  INTESTAZIONE: simbolo piccolo + titolo dello stato (es. CHIUSA, PIN)
#   y    13  linea da 1 pixel
#   y 16-51  CONTENUTO: icona + messaggio, oppure le caselle del PIN
#   y 54-63  LEGENDA: barra piena con i tasti utili adesso, in negativo (es. * CANC ... # OK)
#
#Testi in MAIUSCOLO e senza accenti, come i messaggi LCD del brand.

import framebuf
import ssd1306
import logo
import icone
from componenti_base import ComponenteI2C

#================ DISPLAY ================

class DisplayOLED(ComponenteI2C):
    LARGHEZZA = 128
    ALTEZZA = 64
    CARATTERE = 8               #il font della scheda e' 8x8 pixel
    Y_LINEA = 13                #linea sotto l'intestazione
    Y_LEGENDA = 54              #barra della legenda, alta 10 pixel
    X_TESTO = 28                #testo del messaggio, a destra dell'icona

    def __init__(self, i2c, indirizzo=0x3C):
        super().__init__(i2c, indirizzo)
        self.display = ssd1306.SSD1306_I2C(DisplayOLED.LARGHEZZA, DisplayOLED.ALTEZZA,
                                           i2c, addr=indirizzo)
        self.acceso = True
        self.schermata = None       #descrizione dell'ultima schermata disegnata
        self.pulisci()

    #---------------- disegno di base ----------------

    def pulisci(self):
        self.display.fill(0)
        self.display.show()
        self.schermata = None

    def icona(self, disegno, x, y, colore=1):
        #Disegna un'icona di icone.py: ogni "#" e' un pixel acceso
        for riga, testo in enumerate(disegno):
            for colonna, carattere in enumerate(testo):
                if carattere == "#":
                    self.display.pixel(x + colonna, y + riga, colore)

    def riquadro(self, x, y, larghezza, altezza, pieno=False):
        #Rettangolo con gli angoli arrotondati (raggio 1 pixel), come i riquadri del brand
        if pieno:
            self.display.fill_rect(x, y, larghezza, altezza, 1)
        else:
            self.display.rect(x, y, larghezza, altezza, 1)
        for angolo_x, angolo_y in ((x, y), (x + larghezza - 1, y),
                                   (x, y + altezza - 1), (x + larghezza - 1, y + altezza - 1)):
            self.display.pixel(angolo_x, angolo_y, 0)

    def testo_centrato(self, testo, y):
        x = (DisplayOLED.LARGHEZZA - len(testo) * DisplayOLED.CARATTERE) // 2
        self.display.text(testo, x, y)

    #---------------- parti fisse delle schermate ----------------

    def intestazione(self, titolo):
        self.icona(icone.SIMBOLO_PICCOLO, 0, 0)
        self.display.text(titolo[:13], 16, 2)
        self.display.hline(0, DisplayOLED.Y_LINEA, DisplayOLED.LARGHEZZA, 1)

    def legenda(self, sinistra="", destra=""):
        #Barra piena in fondo allo schermo con il testo in negativo (nero su bianco):
        #sinistra e destra sono brevi testi con il tasto e la sua funzione, es. "* CANC" e "# OK".
        #Restituisce True se la barra c'e', cosi' il contenuto sa quanto spazio ha.
        if not sinistra and not destra:
            return False
        y = DisplayOLED.Y_LEGENDA
        self.riquadro(0, y, DisplayOLED.LARGHEZZA, 10, pieno=True)
        if sinistra:
            self.display.text(sinistra, 2, y + 1, 0)
        if destra:
            x = DisplayOLED.LARGHEZZA - 2 - len(destra) * DisplayOLED.CARATTERE
            self.display.text(destra, x, y + 1, 0)
        return True

    #---------------- schermate ----------------

    def mostra_logo(self):
        #Schermata di avvio: simbolo e nome di InESPugnabile, disegnati sul PC in logo.py.
        #Il display della prof e' anche lui un FrameBuffer: blit() copia l'immagine del logo
        #sul display pixel per pixel, poi show() la manda via I2C.
        immagine = framebuf.FrameBuffer(bytearray(logo.LOGO), logo.LARGHEZZA, logo.ALTEZZA,
                                        framebuf.MONO_HLSB)
        self.display.fill(0)
        self.display.blit(immagine, 0, 0)
        self.display.show()
        self.schermata = "LOGO"

    def mostra_stato(self, titolo, disegno_icona, riga1, riga2="", sinistra="", destra=""):
        #Schermata di stato: icona a sinistra e una o due righe di messaggio (max 12 caratteri),
        #centrate nello spazio tra la linea dell'intestazione e la legenda (o il fondo dello schermo).
        #Ridisegna solo se qualcosa e' cambiato: show() su I2C costa qualche millisecondo.
        schermata = ("STATO", titolo, disegno_icona, riga1, riga2, sinistra, destra)
        if schermata == self.schermata or not self.acceso:
            return
        self.schermata = schermata
        self.display.fill(0)
        self.intestazione(titolo)
        if self.legenda(sinistra, destra):
            centro = (DisplayOLED.Y_LINEA + DisplayOLED.Y_LEGENDA) // 2
        else:
            centro = (DisplayOLED.Y_LINEA + DisplayOLED.ALTEZZA) // 2
        self.icona(disegno_icona, 4, centro - 8)
        if riga2:
            self.display.text(riga1[:12], DisplayOLED.X_TESTO, centro - 10)
            self.display.text(riga2[:12], DisplayOLED.X_TESTO, centro + 2)
        else:
            self.display.text(riga1[:12], DisplayOLED.X_TESTO, centro - 4)
        self.display.show()

    def mostra_pin(self, cifre, lunghezza_max, nascondi=True, nota="", sinistra="", destra=""):
        #Schermata del PIN: una casella per cifra. Le cifre scritte si vedono come pallini
        #(o come numeri se nascondi=False); la prossima casella da riempire ha una barretta in basso.
        schermata = ("PIN", cifre, lunghezza_max, nascondi, nota, sinistra, destra)
        if schermata == self.schermata or not self.acceso:
            return
        self.schermata = schermata
        self.display.fill(0)
        self.intestazione("PIN")
        larghezza, altezza, spazio = 13, 18, 2
        x0 = (DisplayOLED.LARGHEZZA - lunghezza_max * (larghezza + spazio) + spazio) // 2
        y = 18
        for i in range(lunghezza_max):
            x = x0 + i * (larghezza + spazio)
            self.riquadro(x, y, larghezza, altezza)
            if i < len(cifre):
                if nascondi:
                    self.riquadro(x + 4, y + 7, 5, 5, pieno=True)       #pallino
                else:
                    self.display.text(cifre[i], x + 3, y + 5)
            elif i == len(cifre):
                self.display.fill_rect(x + 3, y + altezza - 4, larghezza - 6, 2, 1)   #cursore
        if nota:
            self.testo_centrato(nota, 42)
        self.legenda(sinistra, destra)
        self.display.show()

    #---------------- acceso / spento ----------------

    def accendi(self):
        if not self.acceso:
            self.display.poweron()
            self.acceso = True
            self.schermata = None           #forza il ridisegno

    def spegni(self):
        #Display spento quando nessuno e' davanti alla cassaforte: risparmia batteria
        if self.acceso:
            self.display.poweroff()
            self.acceso = False

    def __str__(self):
        if not self.acceso:
            return "Display: spento"
        if self.schermata is None:
            return "Display: vuoto"
        if self.schermata == "LOGO":
            return "Display: logo"
        return "Display: %s %s" % (self.schermata[0], self.schermata[1])
