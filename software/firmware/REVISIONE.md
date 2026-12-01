# Revisione del firmware, un file alla volta

Il codice si costruisce a passi. A ogni passo un solo file va in revisione: lo leggete, lo provate con il
`main.py` di prova e date l'ok (o chiedete modifiche). Solo dopo l'ok si passa al file successivo.

- `firmware/` contiene i file **approvati** e quello **in revisione**, più i file della prof (invariati).
- `firmware/bozze/` contiene la prima stesura di tutti gli altri file. Non sono approvati: a ogni passo
  il file di turno viene riletto, adattato a quello che è già approvato e spostato in `firmware/`.
- `main.py` è un programma di prova che cambia a ogni passo. Il programma completo è in
  `bozze/main_completo.py` e diventerà il `main.py` vero all'ultimo passo.

## Come si prova un passo

Con Thonny si caricano sulla scheda i file di `firmware/` (non serve la cartella `bozze/`) e si avvia `main.py`.
In cima a `main.py` è scritto cosa si deve vedere.

## Ordine e stato

| Passo | File | Contenuto | Stato |
|---|---|---|---|
| — | `ssd1306.py`, `buzzer_prof.py` | Codice della prof, copiato senza modifiche | non serve revisione |
| 1 | `componenti_base.py` | Classi base: digitale, digitale multiplo, sensore digitale, PWM, I²C | **in revisione** |
| 2 | `config.py` | Pin, soglie, tempi, PIN, rete | bozza |
| 3 | `semaforo.py` | `LedStato`, `Semaforo` | bozza |
| 4 | `buzzer.py` | `Buzzer` non bloccante (estende `BUZZER` della prof) | bozza |
| 5 | `tastierino.py` | `Tastierino4x4` | bozza |
| 6 | `display_oled.py` | `DisplayOLED` | bozza |
| 7 | `sensori_digitali.py` | `SensoreHall`, `SensoreIR`, `SensorePIR` | bozza |
| 8 | `sensore_dht22.py` | `SensoreAmbientale`, `SensoreDHT22` | bozza |
| 9 | `sensore_luce.py` | `SensoreLuceTSL2561` | bozza |
| 10 | `sensore_movimento.py` | `AccelerometroMPU6050` | bozza |
| 11 | `servo.py` | `ServoSG90` | bozza |
| 12 | `stepper.py` | `Stepper28BYJ48` | bozza |
| 13 | `porta.py` | `Porta`: cerniera + chiavistello | bozza |
| 14 | `gestore_pin.py` | `GestorePIN` | bozza |
| 15 | `allarmi.py` | `GestoreAllarmi` | bozza |
| 16 | `rete.py` | `ConnessioneRete` (Wi-Fi + MQTT) | bozza |
| 17 | `cassaforte.py` | `Cassaforte`: logica generale | bozza |
| 18 | `main.py` | Programma completo | bozza (`bozze/main_completo.py`) |

## Passo 1 — `componenti_base.py`

Cinque classi da cui ereditano tutti i componenti, come nel Mini project:

- `ComponenteDigitale`: un pin in uscita con `accendi()` e `spegni()`;
- `ComponenteDigitaleMultiplo`: più pin in uscita, `scrivi_pattern()` e `spegni_tutti()` (per lo stepper);
- `SensoreDigitale`: un pin in ingresso; `attivo_basso` dice se il sensore manda 0 quando rileva,
  `aggiorna()` restituisce `True` solo quando lo stato cambia;
- `ComponentePWM`: un pin PWM con frequenza iniziale e duty a 0;
- `ComponenteI2C`: un dispositivo sul bus I²C **condiviso** (diverso dal Mini project, dove ogni componente
  creava il suo bus: qui sullo stesso bus ci sono tre dispositivi), con `presente()`, `scrivi_registro()`,
  `leggi_registri()`.

Da controllare nella prova: LED, bobine, beep, scansione I²C e PIR come descritto in cima a `main.py`.
