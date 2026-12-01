#InESPugnabile - gestione del PIN dal tastierino
#Le cifre si accumulano, * cancella, # conferma. Dopo troppi errori il tastierino si blocca.

import time

#================ GESTORE PIN ================

class GestorePIN:
    OK = "OK"
    ERRATO = "ERRATO"
    BLOCCATO = "BLOCCATO"
    VUOTO = "VUOTO"

    def __init__(self, pin_segreto="1234", lunghezza_max=8, tentativi_max=3, blocco_ms=30000):
        self.pin_segreto = pin_segreto
        self.lunghezza_max = lunghezza_max
        self.tentativi_max = tentativi_max
        self.blocco_ms = blocco_ms
        self.inserito = ""
        self.tentativi_rimasti = tentativi_max
        self.inizio_blocco = None

    def aggiungi(self, cifra):
        if self.bloccato():
            return False
        if len(self.inserito) < self.lunghezza_max:
            self.inserito += cifra
            return True
        return False

    def cancella(self):
        self.inserito = ""

    def conferma(self, codice=None):
        #Senza argomenti verifica il PIN digitato sul tastierino;
        #con codice verifica quello arrivato da remoto (MQTT). Gli errori contano allo stesso modo.
        if self.bloccato():
            return GestorePIN.BLOCCATO
        if codice is None:
            codice = self.inserito
            self.inserito = ""
        if codice == "":
            return GestorePIN.VUOTO
        corretto = codice == self.pin_segreto
        if corretto:
            self.tentativi_rimasti = self.tentativi_max
            return GestorePIN.OK
        self.tentativi_rimasti -= 1
        if self.tentativi_rimasti <= 0:
            self.inizio_blocco = time.ticks_ms()
            print("PIN: troppi tentativi, tastierino bloccato")
            return GestorePIN.BLOCCATO
        return GestorePIN.ERRATO

    def bloccato(self):
        return self.inizio_blocco is not None

    def secondi_blocco(self, adesso):
        #Secondi che mancano alla fine del blocco
        if self.inizio_blocco is None:
            return 0
        rimasti = self.blocco_ms - time.ticks_diff(adesso, self.inizio_blocco)
        return max(0, (rimasti + 999) // 1000)

    def aggiorna(self, adesso):
        #Restituisce True quando il blocco finisce
        if self.inizio_blocco is None:
            return False
        if time.ticks_diff(adesso, self.inizio_blocco) >= self.blocco_ms:
            self.inizio_blocco = None
            self.tentativi_rimasti = self.tentativi_max
            print("PIN: tastierino sbloccato")
            return True
        return False

    def mascherato(self):
        #Sul display si vedono solo asterischi
        return "*" * len(self.inserito)
