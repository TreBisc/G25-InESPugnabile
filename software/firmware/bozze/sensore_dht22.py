#InESPugnabile - temperatura e umidita' dentro il caveau (DHT22 / AM2302)
#Classi riprese dal Mini project: il DHT22 non va interrogato piu' spesso di ogni 2 secondi.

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
    def __init__(self, pin=4, intervallo=5000):
        super().__init__(max(intervallo, 2000))
        self.sensor = dht.DHT22(Pin(pin))
        self.temperatura = None
        self.umidita = None

    def leggi(self, adesso):
        if not self.puo_leggere(adesso):
            return False
        self.ultima_lettura = adesso
        try:
            self.sensor.measure()
            self.temperatura = self.sensor.temperature()
            self.umidita = self.sensor.humidity()
            return True
        except OSError as errore:
            print("Errore lettura DHT22:", errore)
            return False

    def __str__(self):
        if self.temperatura is None:
            return "DHT22: --"
        return "Temp: %.1f C  Umid: %.1f %%" % (self.temperatura, self.umidita)
