# Bot AI della cassaforte: il "Guardiano" (proposta)

> **Stato:** proposta del 3 dicembre 2026, **da approvare dal gruppo**. Nulla è ancora deciso né ordinato.
> Si aggancia a `PIANO.md` come **Fase 2.2 opzionale**, dopo la dashboard (Fase 2) e il bot Telegram (Fase 2.1).

## L'idea in una riga

Una **seconda scheda**, piccola, montata sul frontale della cassaforte: ha occhio (fotocamera), orecchio
(microfono) e voce (altoparlante). È il **Guardiano** di InESPugnabile: ti saluta quando ti avvicini, risponde
a voce alle domande sulla cassaforte, scatta una foto a chi la tocca e te la manda su Telegram.
Lo stesso "cervello" risponde anche ai **messaggi vocali su Telegram**, quindi il bot funziona sia davanti
alla cassaforte sia da lontano.

La scheda principale (EVA-ZM1) **non cambia**: le due schede si parlano solo via MQTT.

---

## 1. Seconda scheda o espansione? → seconda scheda

| | Espansione sull'EVA-ZM1 (expander GPIO) | **Seconda scheda ESP32-S3** |
|---|---|---|
| Pin | l'expander dà pin lenti (I²C): **non regge** I²S e fotocamera, che vogliono pin veloci nativi | pin nativi tutti suoi |
| Memoria | l'ESP32-WROOM-32SE **non ha PSRAM**: la fotocamera non parte (il driver la richiede) e 5 s di audio non stanno in RAM | 8 MB di PSRAM |
| Firmware | `main.py` già pieno (16 passi): audio e foto lo rallenterebbero e rischiano di bloccare allarmi e motori | firmware separato: se il Guardiano si blocca, la cassaforte continua a funzionare |
| Revisione | toccherebbe file già approvati | file nuovi, nessun passo approvato da rifare |
| Cosa mostra all'esame | — | **sistema distribuito**: due nodi IoT che collaborano via MQTT (argomento da corso) |

Conclusione: **seconda scheda**. L'expander non risolve il problema vero, che è la memoria.

### La tua seconda ESP32 va bene?

Dipende dal modello. Guarda la scritta sul modulo metallico:

| Modulo scritto sul chip | Microfono + altoparlante | Fotocamera | Verdetto |
|---|---|---|---|
| **ESP32-S3-WROOM-1 N8R8 / N16R8** (la "R" = PSRAM) | sì | sì, se la scheda ha il connettore fotocamera (es. Freenove S3 CAM) o con un modulo OV2640 a parte | **ottima**, non serve comprare la scheda |
| **ESP32-CAM (AI-Thinker)** | difficile: la fotocamera occupa una delle due periferiche I²S e restano pochissimi pin liberi | sì (OV2640) | va bene **solo per le foto**; per la voce serve un'altra scheda |
| **ESP32-WROOM-32 / DevKit classico** (senza "R") | sì, ma l'audio va mandato a pezzi (poca RAM) | no (manca PSRAM) | va bene per un Guardiano **solo voce**, senza fotocamera |
| ESP32-C3 / C6 | sconsigliata (un solo core, poca RAM, niente fotocamera) | no | no |

**Verifica fatta (foto del 3 dicembre):** la scheda che hai è una **HW-394**, DevKit da 30 pin con modulo
**ESP32-32D N4** (chip ESP32 classico dual core, 4 MB di flash, **niente PSRAM**), USB-C con convertitore CH340C.
Quindi rientra nella riga "DevKit classico":

- **Fotocamera: no.** Senza PSRAM il driver non parte.
- **Voce: sì, ma stretta.** In MicroPython restano circa 100 KB liberi: 3 s di audio a 16 kHz ne occupano già
  96 KB. Bisognerebbe mandare l'audio a pezzi mentre registra e riprodurre la risposta a pezzi mentre arriva:
  si può fare, ma è il pezzo più difficile del progetto.

**Decisione consigliata: si compra la XIAO** (una scheda fa tutto) e la HW-394 diventa la **scheda da banco**:
- con il firmware MicroPython normale, che supporta già `machine.I2S`, ci provate **subito** INMP441 e
  MAX98357A (passi G1–G3) mentre la XIAO arriva; il codice poi passa alla XIAO cambiando solo i pin in `config.py`;
- resta come ricambio della EVA-ZM1 per le prove della Fase 1.

**Alternativa a costo minimo:** Guardiano **solo voce** sulla HW-394 (INMP441 + MAX98357A + altoparlante, circa
12 €), senza foto su allarme né `/foto`. Si risparmiano circa 20 €, ma si perde la parte più spettacolare per la
demo e si prende la strada più difficile per l'audio.

---

## 2. I pezzi

### Scelta consigliata: Seeed Studio XIAO ESP32S3 Sense (tutto in uno)

| Caratteristica | Valore |
|---|---|
| Processore | ESP32-S3, dual core 240 MHz |
| Memoria | **8 MB PSRAM**, 8 MB flash |
| Fotocamera | **OV3660** (3 MP) staccabile; alcuni esemplari hanno ancora l'OV2640 (2 MP). Entrambe supportate |
| Microfono | **digitale PDM integrato** sulla scheda Sense |
| Altro | slot microSD (fino a 32 GB), Wi-Fi 2,4 GHz + Bluetooth 5, USB-C, **piazzole per batteria LiPo con caricatore** |
| Dimensioni | 21 × 17,5 mm (sta dietro un foro sul frontale) |
| Prezzo indicativo | circa 14–15 $ da Seeed; in Italia 18–25 € (Amazon, Mouser, RS) |

Perché questa: fotocamera, microfono e PSRAM in un pezzo solo, minuscola, e ha il caricatore LiPo, quindi resta
coerente con "la cassaforte va solo a batteria". Il firmware MicroPython con fotocamera già compilato
([micropython-camera-API](https://github.com/cnadler86/micropython-camera-API)) prevede proprio il modello XIAO ESP32S3.

### Il resto

| Pezzo | Modello | Specifiche che contano | Prezzo indicativo |
|---|---|---|---|
| Amplificatore | **MAX98357A** (I²S, classe D, mono) | 3,2 W su 4 Ω a 5 V; **circa 1,3 W a 3,3 V**; nessun MCLK; 8–96 kHz; 2,7–5,5 V | 3–7 € |
| Altoparlante | 4 Ω 3 W, Ø 40 mm (o 8 Ω 2 W, Ø 28 mm se lo spazio è poco) | impedenza **≥ 4 Ω** (limite del MAX98357A) | 3–5 € |
| Microfono di riserva | **INMP441** (I²S, MEMS) | 24 bit, SNR 61 dBA, −26 dBFS, 1,4 mA | 3 € |
| Pulsante "parla" | pulsante 12 mm da pannello (o uno dei due del kit) | | 1–2 € |
| LED di stato | 1 LED (o 1 WS2812 RGB) | "ti ascolto / ci penso / parlo" | <1 € |
| Batteria | LiPo 3,7 V 1000–1200 mAh con connettore JST | si salda alle piazzole BAT della XIAO, si ricarica dall'USB-C | 7–10 € |

**Totale: circa 35–50 €**, quasi tutto la XIAO. Ordinate da Amazon arrivano in 1–2 giorni; da AliExpress 2–3
settimane, troppo tardi per i tempi del progetto.

**Perché anche l'INMP441:** il microfono integrato della XIAO è PDM. In Arduino funziona subito, ma in
MicroPython il supporto PDM di `machine.I2S` non è garantito. L'INMP441 è I²S standard, sicuramente supportato,
e sente meglio da lontano: con 3 € ci togliamo il rischio. Si prova prima l'integrato; se non va, si usa questo.

### Pin della XIAO (bozza)

Sulla Sense la microSD usa D8–D10 e il microfono integrato usa pin interni: restano D0–D7.

| Pin | Collegamento |
|---|---|
| D0, D1, D2 | MAX98357A: BCLK, LRC, DIN |
| D3, D4, D5 | INMP441: SCK, WS, SD (solo se serve il microfono di riserva) |
| D6 | pulsante "parla" (verso GND, pull-up interno) |
| D7 | LED di stato |

L'amplificatore prende 3,3 V o la tensione della batteria: niente 5 V sulla cassaforte, quindi la potenza
reale è intorno a 1–1,5 W. Per una voce a 50 cm basta e avanza.

### Alternative valutate (e scartate)
- **Freenove ESP32-S3 WROOM CAM** (N8R8, OV2640, ~20 €): ottima, più pin, ma più grande e senza microfono.
  È la scelta giusta se la tua scheda attuale è già questa.
- **ESP32-S3-BOX-3** (~45 €): ha microfoni, altoparlante e schermo ma niente fotocamera, ed è pensata per
  ESP-IDF/Arduino, non per lo stile MicroPython del progetto.
- **ESP32-CAM AI-Thinker** (~8 €): economica, ma voce e fotocamera insieme sono un incastro di pin e I²S.

---

## 3. Come funziona: tre modi di parlare col Guardiano

Ho confrontato le opzioni che hai proposto:

| Modo | Pro | Contro |
|---|---|---|
| Ascolto continuo appena il PIR rileva qualcuno | "magico" | il PIR oggi segnala sempre presenza (trimmer da regolare); registra anche chi non vuole parlare (privacy); serve una wake word, complessa da fare bene |
| **Pulsante "tieni premuto e parla"** | affidabile, zero falsi avvii, perfetto per la demo | serve un foro in più sul frontale |
| **Vocale su Telegram** | funziona da ovunque, nessun hardware | non è "dentro" la cassaforte |

**Proposta: li combiniamo, ognuno per quello che sa fare meglio.**

1. **Il PIR sveglia, non ascolta.** La scheda principale pubblica già la presenza via MQTT. Il Guardiano la
   riceve, accende il LED e dice *"Ciao, sono il Guardiano. Tieni premuto il pulsante per parlarmi."*
   Se la cassaforte è chiusa e armata, scatta anche una **foto** e la manda su Telegram ("Qualcuno è davanti
   alla cassaforte").
2. **Il pulsante ascolta.** Tieni premuto → LED blu, registra (max 8 s). Lasci → LED giallo "ci penso",
   l'audio va al cervello sul PC, torna la risposta e il Guardiano la dice. Insieme alla domanda parte una foto,
   così il bot può anche **vedere** ("Cosa vedi?", "Ho chiuso bene lo sportello?").
3. **Telegram fa lo stesso da lontano.** Mandi un vocale al bot → risposta vocale + testo. `/foto` → foto
   istantanea dalla fotocamera del Guardiano.
4. **Allarme → foto.** Scossa, luce nel caveau, PIN sbagliato 3 volte: il Guardiano scatta 3 foto e il bot
   Telegram le manda con la causa dell'allarme.

### Cosa sa fare il bot (e cosa no)

**Sa:** dire lo stato (porta, allarme, oggetto nel caveau, temperatura e umidità), leggere il registro eventi
("Chi ha aperto oggi?", "Perché è suonato l'allarme alle 15?"), spiegare come si usa la cassaforte (dalla guida
utente), dire le soglie attuali, descrivere cosa vede la fotocamera.

**Non sa, per scelta:**
- **Aprire la cassaforte a voce.** Una voce si registra e si imita; l'apertura resta tastierino, dashboard e
  `/apri <PIN>` da chat autorizzata. Se gli chiedi di aprire, risponde come si fa.
- **Riconoscere le persone dal volto.** È un dato biometrico (GDPR) e non è affidabile con questa fotocamera:
  descrive ("una persona con la felpa rossa"), non identifica.
- Cambiare le soglie: si fa dalla dashboard. (Si può aggiungere dopo, con conferma.)

Questi limiti sono anche un buon argomento all'orale: sicurezza pensata, non solo funzioni.

---

## 4. Architettura

```
 ┌───────────────────── cassaforte ─────────────────────┐
 │  EVA-ZM1 (invariata)          XIAO ESP32S3 "Guardiano"│
 │  sensori, motori, allarmi     fotocamera, mic, speaker │
 └──────────┬─────────────────────────────┬──────────────┘
            │ MQTT (stato, eventi)        │ MQTT (presenza, allarme → foto)
            │                             │ HTTP POST audio+foto → audio
 ┌──────────▼─────────────────────────────▼──────────────┐
 │ PC (Docker): Mosquitto + Node-RED + "cervello" Python  │
 │   cervello:  STT (Whisper) → Claude (stato + foto)     │
 │              → TTS → WAV                               │
 │   Node-RED:  dashboard + bot Telegram (usa il cervello)│
 └───────────────────────────────────────────────────────┘
```

**Il Guardiano è un "client sottile":** registra, manda, riproduce. Tutta l'intelligenza sta sul PC, dove gira già
Docker per Mosquitto e Node-RED (Fase 2). Si aggiunge un terzo container, il **cervello**, un piccolo servizio
Python con un endpoint `POST /parla`: riceve WAV (+ JPEG facoltativo), restituisce WAV. Lo usano sia il Guardiano
sia il flow Telegram di Node-RED, quindi la logica è scritta una volta sola.

### Il viaggio di una domanda
1. Il Guardiano registra a 16 kHz, 16 bit, mono (32 KB al secondo: 8 s = 256 KB, stanno larghi nella PSRAM).
2. `POST /parla` con il WAV e una foto JPEG.
3. **Speech-to-text:** Whisper (via API, oppure `faster-whisper` in locale sul PC: gratis e offline).
4. **Claude** riceve: la trascrizione, la foto, l'ultimo `stato` e gli ultimi eventi letti da MQTT (topic
   retained), più un prompt di sistema con la personalità del Guardiano, i limiti sopra e un estratto della
   guida utente. Risposte brevi, in italiano, adatte a essere dette a voce.
   Modello: `claude-opus-5-5` con effort basso per tenere bassa l'attesa; `claude-haiku-5-5` se vogliamo
   spendere quasi nulla (a voi la scelta; il costo per domanda è comunque nell'ordine del centesimo o meno).
5. **Text-to-speech:** voce italiana (servizio TTS via API, oppure Kokoro in locale). Il cervello restituisce
   **WAV PCM 16 kHz**: niente MP3 da decodificare sulla scheda, va dritto all'I²S.
6. Il Guardiano riproduce. **Attesa stimata: 4–7 s** dal rilascio del pulsante; per non lasciare silenzio, appena
   lasci il pulsante dice "Mmh, fammi controllare…" (WAV salvato sulla microSD).

### Nuovi topic MQTT
| Topic | Chi scrive | Contenuto |
|---|---|---|
| `unisa_iot/g25/inespugnabile/guardiano/stato` | Guardiano | `online` / `offline` (last will), retained |
| `unisa_iot/g25/inespugnabile/guardiano/eventi` | Guardiano | `DOMANDA`, `FOTO SCATTATA`, errori |
| `unisa_iot/g25/inespugnabile/guardiano/comandi` | Node-RED | `foto`, `parla:<testo>` (fa dire una frase) |

Il Guardiano **ascolta** `stato` ed `eventi` della scheda principale (presenza, allarmi). La scheda principale
non ascolta il Guardiano: resta autonoma.

### Chiavi e segreti
Le chiavi API (Anthropic, STT/TTS) e il token Telegram stanno solo nel file `.env` del cervello sul PC, mai nel
repository, mai sulla scheda. La scheda conosce solo l'indirizzo del PC.

---

## 5. Firmware del Guardiano (MicroPython, stesse regole della Fase 1)

Cartella `software/guardiano/`, stile `STILE_CODICE.md`, un componente alla volta con revisione del gruppo.
Firmware MicroPython con fotocamera precompilato da micropython-camera-API.

| Passo | File | Cosa si prova |
|---|---|---|
| G1 | `config.py`, `main.py`, pulsante e LED (riuso di `componenti_base.py`) | premi → LED |
| G2 | `altoparlante.py` (`machine.I2S` in trasmissione) | suona un WAV dalla microSD |
| G3 | `microfono.py` (PDM integrato, se no INMP441) | registra 5 s, li salva, li riascolta |
| G4 | `fotocamera.py` | scatta un JPEG sulla microSD |
| G5 | `rete.py` (Wi-Fi + MQTT, riuso dalla Fase 1) | `online` sul broker, riceve la presenza |
| G6 | `cervello_client.py` (HTTP POST) | domanda vera → risposta vera |
| G7 | `guardiano.py` (logica: saluto, push-to-talk, foto su allarme) | tutto insieme |

**Piano B:** se audio e fotocamera insieme in MicroPython danno problemi seri (memoria, driver), il Guardiano si
scrive in Arduino C++, dove le librerie per fotocamera e I²S sono più mature. Il resto del progetto non cambia,
perché comunica solo via MQTT/HTTP. Lo decidiamo al passo G3–G4, non prima.

---

## 6. Modello 3D e alimentazione

- **Frontale:** foro Ø ~8 mm per l'obiettivo, griglia per l'altoparlante (Ø 28 o 40 mm), foro per il pulsante,
  foro per il LED. Supporto a slitta per la XIAO dietro il foro dell'obiettivo; l'altoparlante incollato o con
  anello avvitato.
- Dopo le modifiche: `genera_monolite.py`, rigenerare STL e lanciare **`verifica_meccanica.py`** (piatto
  180 × 180 della A1 mini).
- **Alimentazione separata:** batteria LiPo saldata alla XIAO. La 9V della scheda principale non regge anche
  Wi-Fi, fotocamera e amplificatore. Due batterie = un guasto non spegne entrambi.
- **Consumo:** in attesa (Wi-Fi connesso) circa 100 mA; mentre parla e scatta, picchi di 300–500 mA. Con 1000 mAh
  sono circa 8–10 ore accesa: bastano per demo e video; nell'uso reale va alimentata via USB-C.

---

## 7. Tempi (fino alla consegna del 29 gennaio)

Ogni tappa lascia qualcosa di funzionante: se il tempo finisce, ci fermiamo a una tappa senza buttare nulla.

| Tappa | Cosa | Hardware | Quando |
|---|---|---|---|
| **A** | Cervello + Telegram: vocali e testo con risposte AI sullo stato | nessuno | con la Fase 2.1, 10–15 gen |
| **B** | Guardiano con fotocamera: foto su allarme e `/foto` | XIAO | 15–20 gen |
| **C** | Voce sulla cassaforte: saluto con il PIR, pulsante, risposta a voce | + amplificatore, altoparlante | 20–25 gen |
| — | Fori nel frontale e stampa | | in parallelo, entro il 20 gen |

**Da fare subito:** ordinare i pezzi (prima di Natale arrivano senza problemi) e provare la XIAO a banco nelle
pause tra un passo e l'altro della Fase 1, senza rallentarla.

## 8. Decisioni che servono dal gruppo

1. Facciamo il Guardiano? (Se sì: almeno la tappa A, che non costa hardware.)
2. ~~Che modello è l'altra ESP32?~~ È una HW-394 (ESP32 classico, senza PSRAM): XIAO da comprare, oppure
   Guardiano solo voce sulla HW-394.
3. STT e TTS: via API (più semplice, pochi centesimi) o in locale sul PC (gratis, più lavoro)?
4. Modello Claude: Opus 5.5 con effort basso o Haiku 5.5?
5. Personalità del Guardiano (nome, tono): serio da caveau o simpatico?

## Fonti delle specifiche
- XIAO ESP32S3 Sense: [scheda Seeed](https://files.seeedstudio.com/Bazaar/product_pdf/102010635.pdf),
  [Switch Science (OV3660/OV2640)](https://www.switch-science.com/products/8969),
  [CNX Software](https://www.cnx-software.com/2023/03/29/xiao-esp32s3-sense-camera-and-a-microphone-round-touchscreen-display/)
- MAX98357A: [Adafruit](https://learn.adafruit.com/adafruit-max98357-i2s-class-d-mono-amp/pinouts?view=all),
  [DFRobot](https://wiki.dfrobot.com/dfr0954)
- INMP441: [TDK InvenSense](https://invensense.tdk.com/digital/inmp441),
  [Random Nerd Tutorials](https://randomnerdtutorials.com/esp32-inmp441-i2s-microphone-arduino/)
- Firmware MicroPython con fotocamera: [micropython-camera-API](https://github.com/cnadler86/micropython-camera-API)
- Pipeline vocale Whisper/TTS con Node-RED: [forum Node-RED](https://discourse.nodered.org/t/open-voice-assistants/94337)
