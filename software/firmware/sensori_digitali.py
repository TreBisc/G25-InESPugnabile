#InESPugnabile - sensori con uscita digitale
#Hall HW-484 (porta chiusa), IR HW-201 (oggetto nel caveau), PIR HC-SR501.
#Tutti su pin di solo ingresso (34, 36, 39), quindi senza pull interno: il livello lo danno i moduli.
#Lettura, livello attivo e cambio di stato sono nella classe base SensoreDigitale.

from componenti_base import SensoreDigitale

#================ SENSORE HALL ================

class SensoreHall(SensoreDigitale):
    #Sente il magnete nella porta: True = porta appoggiata sul telaio.
    #HW-484: di solito l'uscita DO va a 1 col magnete vicino; la soglia si regola col trimmer
    def __init__(self, pin=34, attivo_basso=False):
        super().__init__(pin, attivo_basso, nome="Porta chiusa")

    def porta_chiusa(self):
        return self.stato


#================ SENSORE IR DI OSTACOLI ================

class SensoreIR(SensoreDigitale):
    #HW-201: uscita bassa quando c'e' un ostacolo, portata regolata col trimmer
    def __init__(self, pin=36, attivo_basso=True, nome="IR"):
        super().__init__(pin, attivo_basso, nome=nome)

    def ostacolo(self):
        return self.stato


#================ SENSORE DI MOVIMENTO PIR ================

class SensorePIR(SensoreDigitale):
    #HC-SR501: uscita alta (3,3 V) per qualche secondo quando vede movimento
    def __init__(self, pin=39, attivo_basso=False):
        super().__init__(pin, attivo_basso, nome="Movimento")

    def movimento(self):
        return self.stato
