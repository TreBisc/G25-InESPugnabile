#InESPugnabile - PASSO 1 della revisione: prova delle classi base (componenti_base.py)
#Questo main cambia a ogni passo: prova solo le classi gia' approvate e quella in revisione.
#Il programma completo (ancora da revisionare) e' in bozze/main_completo.py.
#
#Cosa si deve vedere:
#- il LED rosso del semaforo (GPIO 26) lampeggia ogni mezzo secondo;
#- i 4 LED della schedina ULN2003 si accendono uno alla volta (stepper fermo, si accende una bobina per volta);
#- il buzzer fa un beep all'avvio;
#- sul terminale: i dispositivi I2C trovati e ogni cambio del PIR (passare la mano davanti).

from machine import Pin, I2C
import time
from componenti_base import ComponenteDigitale, ComponenteDigitaleMultiplo, SensoreDigitale
from componenti_base import ComponentePWM, ComponenteI2C

#================ OGGETTI ================

led = ComponenteDigitale(26)
bobine = ComponenteDigitaleMultiplo((16, 17, 19, 23))
pir = SensoreDigitale(39, attivo_basso=False, nome="PIR")
buzzer = ComponentePWM(27, 1000)

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
oled = ComponenteI2C(i2c, 0x3C)
luce = ComponenteI2C(i2c, 0x39)
accelerometro = ComponenteI2C(i2c, 0x68)

#================ VARIABILI GLOBALI ================

led_acceso = False
t_led = time.ticks_ms()

bobina = 0
t_bobina = time.ticks_ms()

t_beep = time.ticks_ms()
beep_attivo = False

#================ FUNZIONI DEL PROGRAMMA ================

def prova_i2c():
    print("Dispositivi I2C:", [hex(indirizzo) for indirizzo in i2c.scan()])
    print("OLED 0x3C presente:", oled.presente())
    print("TSL2561 0x39 presente:", luce.presente())
    print("MPU-6050 0x68 presente:", accelerometro.presente())

def avvia_beep():
    global beep_attivo, t_beep
    buzzer.pwm.duty(512)
    beep_attivo = True
    t_beep = time.ticks_ms()

def aggiorna_beep(adesso):
    global beep_attivo
    if beep_attivo and time.ticks_diff(adesso, t_beep) >= 200:
        buzzer.pwm.duty(0)
        beep_attivo = False

def lampeggia_led(adesso):
    global led_acceso, t_led
    if time.ticks_diff(adesso, t_led) >= 500:
        t_led = adesso
        led_acceso = not led_acceso
        if led_acceso:
            led.accendi()
        else:
            led.spegni()

def scorri_bobine(adesso):
    global bobina, t_bobina
    if time.ticks_diff(adesso, t_bobina) >= 300:
        t_bobina = adesso
        pattern = [0, 0, 0, 0]
        pattern[bobina] = 1
        bobine.scrivi_pattern(pattern)
        bobina = (bobina + 1) % 4

def controlla_pir():
    if pir.aggiorna():
        print(pir)

#================ PROGRAMMA PRINCIPALE ================

print("Passo 1 - prova componenti_base.py")
prova_i2c()
print(pir)
avvia_beep()

try:
    while True:
        adesso = time.ticks_ms()
        lampeggia_led(adesso)
        scorri_bobine(adesso)
        aggiorna_beep(adesso)
        controlla_pir()
except KeyboardInterrupt:
    #Con Stop in Thonny si spegne tutto
    led.spegni()
    bobine.spegni_tutti()
    buzzer.pwm.duty(0)
    print("Prova terminata")
