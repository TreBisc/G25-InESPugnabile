#InESPugnabile - micro servo Tower Pro SG90 (chiavistello della serratura)
#Duty da 26 (0 gradi) a 123 (180 gradi) a 50 Hz, come nella set_angle della prof.

from componenti_base import ComponentePWM

#================ SERVO ================

class ServoSG90(ComponentePWM):
    DUTY_MIN = 26
    DUTY_MAX = 123

    def __init__(self, pin=18, angolo_iniziale=None):
        super().__init__(pin, 50)
        self.angolo = None
        if angolo_iniziale is not None:
            self.imposta_angolo(angolo_iniziale)

    def imposta_angolo(self, angolo):
        angolo = max(0, min(180, angolo))
        if angolo != self.angolo:
            duty = round(ServoSG90.DUTY_MIN +
                         (ServoSG90.DUTY_MAX - ServoSG90.DUTY_MIN) * angolo / 180)
            self.pwm.duty(duty)
            self.angolo = angolo

    def rilascia(self):
        #Duty a 0: il servo smette di tenere la posizione e non consuma.
        #Il chiavistello resta dov'e' perche' il riscontro lo blocca meccanicamente.
        self.pwm.duty(0)
        self.angolo = None

    def __str__(self):
        if self.angolo is None:
            return "Servo: rilasciato"
        return "Servo: %d gradi" % self.angolo
