#InESPugnabile - classi base dei componenti
#Stessa gerarchia del Mini project: ogni componente reale eredita da una di queste.

from machine import Pin, PWM

#================ COMPONENTI DIGITALI ================

class ComponenteDigitale:
    #Un pin in uscita: LED, segnali on/off
    def __init__(self, pin):
        self.pin = Pin(pin, Pin.OUT)
        self.pin.off()

    def accendi(self):
        self.pin.on()

    def spegni(self):
        self.pin.off()


class ComponenteDigitaleMultiplo:
    #Piu' pin in uscita comandati insieme: bobine dello stepper
    def __init__(self, numeri_pin):
        self.pins = [Pin(numero, Pin.OUT) for numero in numeri_pin]
        self.spegni_tutti()

    def scrivi_pattern(self, pattern):
        for pin, valore in zip(self.pins, pattern):
            pin.value(valore)

    def spegni_tutti(self):
        for pin in self.pins:
            pin.off()


class SensoreDigitale:
    #Un pin in ingresso che vale "attivo" o "non attivo".
    #attivo_basso=True: il sensore manda 0 quando rileva qualcosa (es. IR HW-201).
    #I pin 34-39 non hanno resistenze interne: i moduli hanno gia' la loro.
    def __init__(self, pin, attivo_basso=False, pull=None, nome="Sensore"):
        if pull is None:
            self.pin = Pin(pin, Pin.IN)
        else:
            self.pin = Pin(pin, Pin.IN, pull)
        self.attivo_basso = attivo_basso
        self.nome = nome
        self.stato = self.leggi()

    def leggi(self):
        valore = self.pin.value()
        if self.attivo_basso:
            return valore == 0
        return valore == 1

    def aggiorna(self):
        #Restituisce True solo quando lo stato cambia
        nuovo = self.leggi()
        if nuovo != self.stato:
            self.stato = nuovo
            return True
        return False

    def __str__(self):
        return "%s: %s" % (self.nome, "SI" if self.stato else "NO")


#================ COMPONENTI PWM ================

class ComponentePWM:
    def __init__(self, pin, frequenza):
        self.pwm = PWM(Pin(pin, Pin.OUT))
        self.pwm.freq(frequenza)
        self.pwm.duty(0)


#================ COMPONENTI I2C ================

class ComponenteI2C:
    #Tutti i componenti I2C condividono lo stesso bus (OLED, TSL2561, MPU-6050),
    #quindi l'oggetto I2C si crea una volta sola in main.py e si passa qui.
    def __init__(self, i2c, indirizzo):
        self.i2c = i2c
        self.indirizzo = indirizzo

    def presente(self):
        #Controlla che il dispositivo risponda sul bus
        return self.indirizzo in self.i2c.scan()

    def scrivi_registro(self, registro, valore):
        self.i2c.writeto_mem(self.indirizzo, registro, bytes([valore]))

    def leggi_registri(self, registro, quanti):
        return self.i2c.readfrom_mem(self.indirizzo, registro, quanti)
