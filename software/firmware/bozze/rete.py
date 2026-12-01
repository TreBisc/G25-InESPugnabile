#InESPugnabile - Wi-Fi e MQTT
#Stessi passi del codice della prof (wifi.py e MQTT/main.py): WLAN in modalita' station,
#MQTTClient di umqtt.simple, callback per i comandi, check_msg() nel ciclo principale.
#Differenze: la connessione Wi-Fi ha un tempo massimo e, se la rete cade,
#la cassaforte continua a funzionare da sola e riprova a collegarsi ogni tanto.

import time
import network
import ujson
from umqtt.simple import MQTTClient

#================ CONNESSIONE DI RETE ================

class ConnessioneRete:
    def __init__(self, ssid, password, client_id, broker, topic_comandi,
                 timeout_wifi=10000, intervallo_riprova=30000):
        self.ssid = ssid
        self.password = password
        self.client_id = client_id
        self.broker = broker
        self.topic_comandi = topic_comandi
        self.timeout_wifi = timeout_wifi
        self.intervallo_riprova = intervallo_riprova
        self.station = network.WLAN(network.STA_IF)
        self.client = None
        self.collegato = False
        self.ultimo_tentativo = None
        self.ultimi_messaggi = {}       #topic -> ultimo messaggio pubblicato
        self.comandi = []               #comandi ricevuti, letti da Cassaforte

    def connetti_wifi(self):
        print("Connecting to WiFi", end="")
        self.station.active(True)
        if not self.station.isconnected():
            self.station.connect(self.ssid, self.password)
        inizio = time.ticks_ms()
        while not self.station.isconnected():
            if time.ticks_diff(time.ticks_ms(), inizio) >= self.timeout_wifi:
                print(" timeout!")
                return False
            print(".", end="")
            time.sleep(0.1)
        print(" Connected!", self.station.ifconfig()[0])
        return True

    def connetti_mqtt(self):
        print("Connecting to MQTT server... ", end="")
        try:
            self.client = MQTTClient(self.client_id, self.broker)
            self.client.set_callback(self.ricevi)
            self.client.connect()
            self.client.subscribe(self.topic_comandi)
            print("Connected!")
            return True
        except OSError as errore:
            print("errore:", errore)
            self.client = None
            return False

    def connetti(self):
        #Attesa bloccante solo qui, all'avvio o nei tentativi di riconnessione
        self.ultimo_tentativo = time.ticks_ms()
        self.collegato = self.connetti_wifi() and self.connetti_mqtt()
        return self.collegato

    def ricevi(self, topic, msg):
        #Callback chiamata da check_msg(): salva il comando, lo esegue Cassaforte
        print("MQTT ricevuto:", topic, msg)
        self.comandi.append(msg.decode())

    def leggi_comando(self):
        if self.comandi:
            return self.comandi.pop(0)
        return None

    def pubblica(self, topic, dati, solo_se_cambiato=True):
        if not self.collegato:
            return False
        messaggio = ujson.dumps(dati)
        #Come nella prof: si pubblica solo se qualcosa e' cambiato
        if solo_se_cambiato and self.ultimi_messaggi.get(topic) == messaggio:
            return False
        try:
            self.client.publish(topic, messaggio)
            self.ultimi_messaggi[topic] = messaggio
            return True
        except OSError as errore:
            print("Errore pubblicazione MQTT:", errore)
            self.collegato = False
            return False

    def aggiorna(self, adesso):
        if self.collegato:
            try:
                self.client.check_msg()
            except OSError as errore:
                print("Connessione MQTT persa:", errore)
                self.collegato = False
        elif (self.ultimo_tentativo is None or
                time.ticks_diff(adesso, self.ultimo_tentativo) >= self.intervallo_riprova):
            #Riconnessione senza aspettare: se il Wi-Fi c'e' si riprova solo MQTT,
            #altrimenti si rilancia connect() e si controlla al prossimo tentativo.
            #Cosi' la cassaforte non si ferma 10 secondi ogni volta che la rete manca.
            self.ultimo_tentativo = adesso
            if self.station.isconnected():
                self.collegato = self.connetti_mqtt()
            else:
                print("WiFi assente, nuovo tentativo in corso")
                try:
                    self.station.connect(self.ssid, self.password)
                except OSError as errore:
                    print("Errore WiFi:", errore)
