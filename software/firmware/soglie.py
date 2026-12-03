#InESPugnabile - soglie dinamiche
#Le soglie partono dai valori di config.py, si cambiano mentre la scheda e' accesa e
#restano salvate nel file soglie.json sulla scheda, quindi valgono anche dopo un riavvio.
#Chi usa una soglia NON la copia: la chiede al gestore a ogni controllo con valore(nome),
#cosi' una modifica vale subito.

import ujson

#================ GESTORE DELLE SOGLIE ================

class GestoreSoglie:
    def __init__(self, definizioni, nome_file="soglie.json"):
        #definizioni: {nome: (valore iniziale, minimo, massimo)}, da config.py
        self.definizioni = definizioni
        self.nome_file = nome_file
        self.valori = {}
        for nome in definizioni:
            self.valori[nome] = definizioni[nome][0]
        self.carica()

    def controlla(self, nome, valore):
        #Restituisce il valore convertito in numero, oppure None se non va bene.
        #valore puo' essere un testo ("5000"): e' cosi' che arriva da un comando.
        if nome not in self.definizioni:
            return None
        iniziale, minimo, massimo = self.definizioni[nome]
        try:
            numero = type(iniziale)(valore)     #intero o con la virgola, come il valore iniziale
        except (ValueError, TypeError):
            return None
        if minimo <= numero <= massimo:
            return numero
        return None

    def valore(self, nome):
        return self.valori[nome]

    def imposta(self, nome, valore):
        #Cambia una soglia e la salva. False se il nome non esiste o il valore e' fuori dai limiti
        numero = self.controlla(nome, valore)
        if numero is None:
            return False
        if numero != self.valori[nome]:         #la flash si scrive solo se serve
            self.valori[nome] = numero
            self.salva()
        return True

    def carica(self):
        #Se il file manca o e' rovinato restano i valori di config.py
        try:
            with open(self.nome_file) as file:
                salvate = ujson.load(file)
        except (OSError, ValueError):
            print("SOGLIE: valori iniziali di config.py")
            return
        if not isinstance(salvate, dict):
            return
        for nome in salvate:
            numero = self.controlla(nome, salvate[nome])
            if numero is not None:
                self.valori[nome] = numero
        print("SOGLIE: lette da", self.nome_file)

    def salva(self):
        try:
            with open(self.nome_file, "w") as file:
                ujson.dump(self.valori, file)
        except OSError as errore:
            print("Errore salvataggio soglie:", errore)     #la soglia vale comunque fino al riavvio

    def come_dizionario(self):
        #Copia da pubblicare in MQTT (passo 15)
        return dict(self.valori)

    def __str__(self):
        return "Soglie: " + ", ".join(["%s=%s" % (nome, self.valori[nome]) for nome in self.valori])
