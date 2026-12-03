# Firmware InESPugnabile

MicroPython per la Zerynth EVA-ZM1 (ESP32-WROOM-32SE). Stile del codice: [`../STILE_CODICE.md`](../STILE_CODICE.md).

> **Sviluppo a passi:** il codice si approva un file alla volta, vedi [`REVISIONE.md`](REVISIONE.md).
> I file non ancora approvati stanno in `bozze/`; la tabella qui sotto descrive il firmware completo.

## Come caricarlo

1. Con Thonny, copiare **tutti** i file `.py` di questa cartella nella radice della scheda.
2. In `config.py` impostare `WIFI_SSID`, `WIFI_PASSWORD` e il `PIN_SEGRETO` (oppure `USA_RETE = False` per provare senza rete).
3. Riavviare la scheda: parte `main.py`. Sul terminale si vedono i dispositivi I²C trovati (attesi `0x39`, `0x3c`, `0x68`).

## File

| File | Contenuto |
|---|---|
| `main.py` | Crea tutti gli oggetti e fa girare il ciclo principale |
| `config.py` | Pin, soglie, tempi, PIN, Wi-Fi e MQTT |
| `cassaforte.py` | `Cassaforte`: coordina tastierino, porta, allarmi, display, semaforo, buzzer, rete |
| `porta.py` | `Porta`: macchina a stati di cerniera (stepper) e chiavistello (servo), posizione dai sensori |
| `gestore_pin.py` | `GestorePIN`: inserimento, verifica, tentativi e blocco |
| `allarmi.py` | `GestoreAllarmi`: scossa, luce nel caveau, porta forzata, troppi PIN errati |
| `rete.py` | `ConnessioneRete`: Wi-Fi e MQTT come nel codice della prof, con riconnessione |
| `componenti_base.py` | Classi base: `ComponenteDigitale`, `ComponenteDigitaleMultiplo`, `SensoreDigitale`, `ComponentePWM`, `ComponenteI2C` |
| `tastierino.py` | `Tastierino4x4`: scansione a matrice con debounce |
| `display_oled.py` | `DisplayOLED`: logo all'avvio, schermate di stato e del PIN con layout fisso, ridisegna solo se cambia |
| `logo.py` | Schermata di avvio 128×64 (simbolo + nome), generata da `../strumenti/genera_logo_oled.py` |
| `icone.py` | Icone del display (simbolo piccolo, lucchetti, avviso, ingranaggio) disegnate pixel per pixel |
| `semaforo.py` | `LedStato`, `Semaforo`: colori fissi o lampeggianti |
| `buzzer.py` | `Buzzer`: parte dalla `BUZZER` della prof, suoni non bloccanti |
| `sensori_digitali.py` | `SensoreHall`, `SensoreIR`, `SensorePIR` |
| `soglie.py` | `GestoreSoglie`: soglie modificabili a scheda accesa, salvate in `soglie.json` |
| `sensore_dht22.py` | `SensoreAmbientale`, `SensoreDHT22` (dal Mini project) |
| `sensore_luce.py` | `SensoreLuceTSL2561`: lux dai due canali del sensore, riferimento a riposo |
| `sensore_movimento.py` | `AccelerometroMPU6050`: scostamento dall'accelerazione a riposo |
| `servo.py` | `ServoSG90` (duty 26–123 della prof) |
| `stepper.py` | `Stepper28BYJ48`: half-step della prof, un passo per chiamata |
| `ssd1306.py` | Driver OLED della prof, invariato |

## Collegamenti

| Componente | GPIO |
|---|---|
| I²C SDA / SCL (OLED, TSL2561, MPU-6050) | 21 / 22 |
| Tastierino righe R1–R4 | 32, 33, 13, 5 |
| Tastierino colonne C1–C4 | 14, 15, 2, 0 |
| Semaforo rosso / giallo / verde | 26 / 12 / 25 |
| Buzzer | 27 |
| Hall HW-484 (DO) | 34 |
| IR oggetto nel caveau | 36 |
| PIR HC-SR501 | 39 |
| DHT22 | 4 |
| Servo SG90 | 18 |
| ULN2003 IN1–IN4 | 16, 17, 19, 23 |
| Pulsante di reset | EN ↔ GND |

Usati 23 pin (il 35, solo ingresso, è libero). GPIO 0, 2, 5, 12 e 15 sono pin di avvio dell'ESP32: sono stati messi dove non danno problemi
(colonne con pull-up, righe, LED verso GND sul 12), ma **va controllata la piedinatura della EVA-ZM1**
prima di cablare. Servo e stepper vanno alimentati dai 5 V dell'HW-131, con la massa in comune all'ESP32.

## Uso

- **Aprire:** PIN e `#` sul tastierino, oppure `apri:<PIN>` via MQTT. Il servo sfila il chiavistello, lo stepper apre
  contando i passi dalla porta chiusa (1024 = 90°). Se il magnete non si stacca dal sensore Hall entro `MARGINE_PASSI`, è un guasto.
- **Chiudere:** `C` (o `#` a porta aperta). Lo stepper chiude finché il sensore Hall non sente il magnete,
  fa ancora `PASSI_ACCOSTO` passi per appoggiare la porta alla battuta (da lì si contano i passi dell'apertura),
  poi il servo blocca il chiavistello e parte la sorveglianza.
- **Accensione a porta aperta, guasto o porta forzata:** la posizione non è nota, quindi `apri` viene rifiutato
  ("Chiudi prima (C)"). Chiudendo con `C` si ritrova lo zero.
- `*` cancella il PIN, `A` mostra lo stato della rete e i lux. `B` e `D` sono liberi.
- Con l'allarme acceso il PIN giusto spegne solo l'allarme; per aprire va inserito di nuovo.
- Dopo `TENTATIVI_MAX` errori il tastierino si blocca per `BLOCCO_MS` e scatta l'allarme `PIN`.
- Senza movimento davanti (PIR) per 30 s display e semaforo si spengono; la sorveglianza resta attiva.

## MQTT

| Topic | Verso | Contenuto |
|---|---|---|
| `unisa_iot/g25/inespugnabile/stato` | ESP32 → | JSON: `porta`, `allarme`, `temperatura`, `umidita`, `lux`, `oggetto`, `tentativi`, `bloccato` (ogni 5 s, solo se cambiato) |
| `unisa_iot/g25/inespugnabile/eventi` | ESP32 → | JSON `{"evento": "APERTURA"}`, `"ALLARME SCOSSA"`, `"PIN ERRATO"`… |
| `unisa_iot/g25/inespugnabile/comandi` | → ESP32 | `apri:<PIN>` (es. `apri:1234`), `chiudi`, `stato`. Il PIN serve perché il broker è pubblico; gli errori da rete contano come quelli dal tastierino |

## Da tarare sul banco

- `HALL_ATTIVO_BASSO`, `IR_ATTIVO_BASSO`: livello delle uscite dei moduli (trimmer).
- `VERSO_APERTURA` e `PASSI_APERTURA`: verso di rotazione e passi per 90° sulla cerniera vera.
- `PASSI_ACCOSTO`: aumentarlo finché la porta si appoggia sempre alla battuta, con pochi passi in più. Il chiavistello
  entra solo se la porta è a filo entro circa 0,3° (3–4 passi).
- `ANGOLO_BLOCCATO` / `ANGOLO_SBLOCCATO` del chiavistello.
- soglia `luce_lux` e `SOGLIA_SCOSSA_G`: guardare i valori stampati con la cassaforte chiusa e ferma.
