#InESPugnabile - sistema di allarme
#Con la porta chiusa la cassaforte sorveglia se stessa:
#- SCOSSA: l'accelerometro sente che viene sollevata, inclinata o scossa;
#- LUCE:   entra luce nel caveau, quindi la porta e' aperta o forzata;
#- PORTA:  il sensore Hall non sente piu' il magnete, la porta si e' staccata dal telaio;
#- PIN:    troppi PIN sbagliati di fila.
#L'allarme resta attivo finche' non si inserisce il PIN giusto; la sirena tace da sola dopo un po'.

import time

#================ GESTORE ALLARMI ================

class GestoreAllarmi:
    def __init__(self, accelerometro, sensore_luce, hall, soglia_lux=5.0, durata_sirena=60000):
        self.accelerometro = accelerometro
        self.sensore_luce = sensore_luce
        self.hall = hall
        self.soglia_lux = soglia_lux
        self.durata_sirena = durata_sirena
        self.causa = None
        self.inizio = None
        self.sorveglianza = False
        self.inizio_sorveglianza = 0
        self.assestamento = 1500        #ms dopo la chiusura in cui non si controlla nulla
        self.nuovo_allarme = False      #True per un solo giro quando scatta un allarme

    def attiva_sorveglianza(self):
        #Da chiamare quando la porta ha finito di chiudersi.
        #Le misure vecchie (prese a porta aperta) si buttano: il riferimento
        #dell'accelerometro e la luce si rileggono dopo un attimo di assestamento.
        self.accelerometro.riferimento = None
        self.sensore_luce.lux = None
        self.inizio_sorveglianza = time.ticks_ms()
        self.sorveglianza = True
        print("ALLARMI: sorveglianza attiva")

    def disattiva_sorveglianza(self):
        self.sorveglianza = False

    def attiva(self, causa):
        if self.causa is None:
            self.causa = causa
            self.inizio = time.ticks_ms()
            self.nuovo_allarme = True
            print("ALLARME:", causa)
        elif causa not in self.causa:
            #Piu' cause insieme, come nel Mini project ("TEMP+UMID")
            self.causa = self.causa + "+" + causa
            print("ALLARME:", self.causa)

    def disattiva(self):
        if self.causa is not None:
            print("ALLARME DISATTIVATO:", self.causa)
        self.causa = None
        self.inizio = None

    def attivo(self):
        return self.causa is not None

    def sirena_attiva(self, adesso):
        if self.causa is None:
            return False
        return time.ticks_diff(adesso, self.inizio) < self.durata_sirena

    def aggiorna(self, adesso):
        self.nuovo_allarme = False
        nuova_misura = self.accelerometro.leggi(adesso)
        self.sensore_luce.leggi(adesso)

        if not self.sorveglianza:
            return
        if time.ticks_diff(adesso, self.inizio_sorveglianza) < self.assestamento:
            return

        if self.accelerometro.riferimento is None:
            #La prima misura dopo l'assestamento diventa il riferimento a riposo
            if nuova_misura:
                self.accelerometro.calibra()
        elif nuova_misura and self.accelerometro.mossa():
            self.attiva("SCOSSA")

        if self.sensore_luce.lux is not None and self.sensore_luce.lux > self.soglia_lux:
            self.attiva("LUCE")

        if not self.hall.porta_chiusa():
            self.attiva("PORTA")

    def testo_display(self):
        if self.causa:
            return "AL: " + self.causa
        return None
