# Stile del codice — InESPugnabile

Riassunto delle convenzioni ricavate dai programmi del corso, da rispettare in tutto il firmware.

Fonti studiate:

- codice della prof: `laboratorio/Codice Python (prof)/` (`8.buzzer.py`, `4. photoresistor.py`, `step_motor.py`,
  `oled_led_photo_servo.py`, `oled/ssd1306.py`, `wifi.py`, `MQTT/main.py`, pulsanti con e senza debounce);
- programmi del gruppo G25: `laboratorio/consegne_G25/07 Mini project/Mini Project.py` (il riferimento principale),
  `06 Laboratory 10-11-26/G25.py`, gli esercizi sulle classi (`02 Python - Class/`);
- requisiti dei testi di laboratorio (`laboratorio/testi/Mini project 17-11-2026.pdf`).

## Linguaggio e piattaforma

- **MicroPython** su ESP32, caricato con **Thonny**. Tutti i file `.py` vanno copiati nella radice della scheda;
  il programma parte da `main.py`.
- Librerie usate: `machine` (`Pin`, `PWM`, `ADC`, `I2C`), `time`, `dht`, `network`, `ujson`, `umqtt.simple`,
  più `ssd1306.py` della prof (copiato così com'è).

## Nomi

- **Italiano** per classi, metodi, variabili e messaggi: `leggi()`, `aggiorna()`, `imposta_angolo()`, `vai_a()`,
  `spegni_tutti()`, `temperatura`, `umidita` (senza accento nei nomi), `ultima_lettura`.
- Classi in `CamelCase` con il nome del componente o del ruolo: `SensoreDHT22`, `ServoSG90`, `Stepper28BYJ48`,
  `DisplayOLED`, `GestoreAllarmiVisivi`, `SilenziamentoAllarme`.
- Costanti in `MAIUSCOLO`, anche come attributi di classe: `SEQUENZA`, `APERTA`, `CHIUSA`, `INTERMEDIA`.
- Stati e modalità come stringhe leggibili: `"AUTO"`, `"MANUALE"`, `"APERTA"`, `"CHIUSA"`.
- L'istante corrente si chiama sempre `adesso = time.ticks_ms()`.

## Struttura delle classi

- **Una classe per componente**, con il pin come parametro del costruttore e un valore di default:
  `def __init__(self, pin=4):`.
- **Classi base per famiglia** e sottoclassi con `super().__init__(...)`, come nel Mini project:
  `ComponenteAnalogico`, `ComponenteI2C`, `ComponentePWM`, `ComponenteDigitale`, `ComponenteDigitaleMultiplo`.
- **Classi "gestore"** separate dai componenti per la logica: ricevono gli oggetti componente nel costruttore
  (`VentilazioneAutomatica(servo)`, `SchermaturaSolare(stepper)`, `GestoreModalita(...)`).
- Lo stato è salvato negli attributi (`self.valore`, `self.angolo`, `self.posizione`, `self.acceso`) e il metodo
  di lettura lo aggiorna e lo restituisce.
- Si scrive sull'hardware solo quando il valore cambia (`if angolo != self.angolo:`).
- `__str__` per stampare lo stato di un componente con `print(oggetto)` (stile lab 10-11).
- Docstring brevi solo dove servono; la prof usa le docstring `""" ... """` con `:parameter` nelle sue classi.

## Programma non bloccante

Requisito esplicito dei lab: niente `sleep` nel ciclo principale, pulsanti e allarmi devono restare reattivi.

- Ogni componente "che dura nel tempo" ha `aggiorna(adesso)` e decide da solo se è il suo momento:

  ```python
  if time.ticks_diff(adesso, self.ultima_lettura) < self.intervallo:
      return
  ```

- I tempi si confrontano **solo** con `time.ticks_diff()` (mai sottrazioni dirette).
- Il DHT22 si legge ogni 2 secondi o più.
- I motori si muovono un passo per chiamata (`Stepper28BYJ48.aggiorna`), e a fine corsa le bobine si spengono.
- Il buzzer suona sequenze di beep senza bloccare (`beep(freq, durata, ripetizioni)` + `aggiorna()`).
- Debounce dei pulsanti senza bloccare: stato stabile dopo 50 ms, si segnala la pressione una sola volta.
- Letture dei sensori dentro `try/except OSError`, con `print("Errore lettura ...:", errore)` e `return False`.

## Valori di riferimento già usati nel corso

- Servo SG90: PWM a 50 Hz, `duty` da 26 (0°) a 123 (180°), dalla `set_angle` della prof.
- Stepper 28BYJ-48 + ULN2003: sequenza half-step a 8 stati della prof, 4096 mezzi passi per giro,
  un passo ogni 2–3 ms.
- Buzzer passivo: `PWM` con `duty(512)` per suonare e `duty(0)` per tacere; note dalla tabella della prof.
- OLED SSD1306 128×64 su I²C 0, SDA 21, SCL 22, `freq=400000`; testo 8×8 px, quindi 16 caratteri per riga
  e righe a `y = 0, 12, 22, 32, 42, 54` come nel Mini project.
- ADC: `atten(ADC.ATTN_11DB)` e `width(ADC.WIDTH_12BIT)`, valori 0–4095.
- MQTT: `MQTTClient(client_id, broker)`, `set_callback`, `subscribe`, `check_msg()` nel ciclo,
  `publish(topic, ujson.dumps({...}))` solo se il messaggio è cambiato; topic con prefisso `unisa_iot/`.

## Aspetto del file

- Intestazioni di sezione nel formato del gruppo:

  ```python
  #================ CLASSI DEI COMPONENTI ================
  ```

- Ordine dentro `main.py`: import → configurazione → oggetti → variabili globali → funzioni →
  `#================ PROGRAMMA PRINCIPALE ================` con `while True:`.
- Commenti in italiano, brevi, sopra o subito sotto la riga che spiegano (stile lab: `#Commento` attaccato).
  Le parti nuove o meno ovvie (registri I²C, macchina a stati) si commentano di più, come fa la prof.
- `print` di stato in maiuscolo per gli eventi importanti: `print("ALLARME:", causa)`,
  `print("VENTILAZIONE: FINESTRA APERTA")`.
- Formattazione con `"{:.1f}".format(x)` o `"%d" % x`.

## Divisione in file (scelta per il progetto)

Il progetto è più grande dei lab, quindi le classi stanno in file separati, importati da `main.py`:
un file per famiglia di componenti o per gestore, tutti nella stessa cartella (`software/firmware/`).
I valori da cambiare (pin, soglie, PIN, Wi-Fi, MQTT) stanno tutti in `config.py`.
