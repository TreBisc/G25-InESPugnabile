#InESPugnabile - temperatura e umidita' dentro il caveau (DHT22 / AM2302)
#Classi riprese dal Mini project: il DHT22 non va interrogato piu' spesso di ogni 2 secondi.
#Attenzione: measure() ferma la scheda per circa 270 ms (sono attese dentro la libreria dht),
#quindi main.py la fa solo quando nessuno sta usando il tastierino e il buzzer tace.

import time
import dht
from machine import Pin

#================ SENSORE AMBIENTALE ================

class SensoreAmbientale:
    def __init__(self, intervallo=2000):
        self.ultima_lettura = None
        self.intervallo = intervallo

    def puo_leggere(self, adesso):
        if self.ultima_lettura is None:
            return True
        return time.ticks_diff(adesso, self.ultima_lettura) >= self.intervallo


#================ DHT22 ================

class SensoreDHT22(SensoreAmbientale):
    ERRORI_MAX = 3          #dopo tre letture sbagliate di fila il valore vecchio non vale piu'

    def __init__(self, pin=4, intervallo=10000):
        super().__init__(max(intervallo, 2000))
        self.sensor = dht.DHT22(Pin(pin))
        self.temperatura = None
        self.umidita = None
        self.errori = 0         #letture sbagliate di fila

    def leggi(self, adesso):
        if not self.puo_leggere(adesso):
            return False
        self.ultima_lettura = adesso
        try:
            self.sensor.measure()
            self.temperatura = self.sensor.temperature()
            self.umidita = self.sensor.humidity()
            self.errori = 0
            return True
        except Exception as errore:
            #Non basta OSError (sensore che non risponde): se i dati arrivano rovinati
            #la libreria dht lancia Exception("checksum error")
            print("Errore lettura DHT22:", errore)
            self.errori += 1
            if self.errori >= SensoreDHT22.ERRORI_MAX:
                self.temperatura = None
                self.umidita = None
            return False

    def __str__(self):
        if self.temperatura is None:
            return "DHT22: --"
        return "Temp: %.1f C  Umid: %.1f %%" % (self.temperatura, self.umidita)
