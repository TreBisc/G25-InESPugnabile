# Piano di sviluppo InESPugnabile (G25)

## Contesto

Progetto d'esame IoT: cassaforte stampata in 3D con ESP32 (Zerynth EVA-ZM1), MicroPython.
Consegna entro **ven 29 gennaio 2027** (oggi 1 dicembre 2026: circa 8 settimane).

Cosa c'è già:
- firmware completo **in bozza** (`software/firmware/bozze/`, 17 file) e il flusso di revisione
  un file alla volta già avviato (`firmware/REVISIONE.md`, passo 1 `componenti_base.py` in revisione);
- convenzioni del codice in `software/STILE_CODICE.md` (stile prof + Mini project G25);
- modello 3D parametrico Monolite v1 (`stampa/cad/genera_monolite.py`), quote ancora nominali;
- brand e token (`brand/`), elenco componenti (`hardware/componenti.html`).

Novità da integrare: la prof chiede **soglie dinamiche**. Decisione presa: soglie **modificabili a runtime**
(dashboard/MQTT, salvate sulla scheda) **e auto-tarate** (riferimento misurato a riposo alla chiusura).

## Le fasi

| Fase | Cosa | Periodo indicativo |
|---|---|---|
| 1 | Firmware, una classe alla volta con revisione del gruppo | 1 – 22 dic |
| 2 | Interfaccia web: **Mosquitto + Node-RED Dashboard via MQTT** | 23 dic – 10 gen |
| 2.1 | Bot Telegram dentro Node-RED (**opzionale**, solo se c'è tempo) | 10 – 15 gen |
| 3 | Modello 3D: misure, provini, stampa definitiva, montaggio | misure/provini **in parallelo da subito**, stampa entro 15 gen |
| 4 | Video, PowerPoint, **guida utente** | 18 – 28 gen |

Ritocchi rispetto alla prima lista:
1. La Fase 3 **parte in parallelo** alla Fase 1 (misure col calibro e provini): la stampa richiede 15–30 ore
   e gli errori di quota vanno scoperti presto, non a gennaio.
2. Alla fine della Fase 1 aggiungo un **collaudo su banco** (tutto il firmware insieme, su breadboard) prima di
   passare alla dashboard.
3. Nella Fase 4 entra anche la **guida utente**, che è già nel `TODO.md` tra le cose "a progetto finito".

---

## Fase 1 — Firmware a passi, un componente alla volta

### Flusso di ogni passo
1. Si aggiunge **un componente**: la sua classe passa da `bozze/` a `firmware/`, adattata ai file già approvati
   e a `STILE_CODICE.md`.
2. `config.py` riceve solo i pin e i valori di quel componente.
3. `main.py` è il **programma centrale vero** e cresce a ogni passo: si aggiungono l'oggetto nuovo e le righe
   che lo fanno funzionare. In cima sono scritti i file da caricare, i collegamenti e cosa si deve vedere.
4. Voi caricate con Thonny, provate, leggete il codice e date l'ok o chiedete modifiche.
5. Solo dopo l'ok: stato **approvato** in `REVISIONE.md`, commit nel submodule (se me lo chiedete) e passo successivo.

Nessuna bozza viene cancellata: ogni file esce da `bozze/` solo quando arriva il suo passo.

### Ordine

| Passo | Componente | File | Note |
|---|---|---|---|
| 1 | Semaforo | `componenti_base.py`, `semaforo.py` | più `config.py` e `main.py`, che poi crescono |
| 2 | Buzzer | `buzzer_prof.py`, `buzzer.py` | |
| 3 | Display OLED | `ssd1306.py`, `display_oled.py` | |
| 4 | Tastierino 4×4 | `tastierino.py` | |
| 5 | PIR, Hall, IR | `sensori_digitali.py` | |
| 6 | Soglie dinamiche | **`soglie.py`** (nuovo) | `GestoreSoglie`, vedi sotto |
| 7 | DHT22 | `sensore_dht22.py` | |
| 8 | Luce TSL2561 | `sensore_luce.py` | + riferimento a riposo (auto-taratura) |
| 9 | Accelerometro MPU-6050 | `sensore_movimento.py` | soglia letta dal gestore a ogni controllo |
| 10 | Servo SG90 | `servo.py` | |
| 11 | Stepper 28BYJ-48 | `stepper.py` | |
| 12 | Porta | `porta.py` | servo + stepper + Hall insieme (zero dal Hall, 90° contati in passi) |
| 13 | PIN | `gestore_pin.py` | |
| 14 | Allarmi | `allarmi.py` | usa riferimento + margine, soglie dal gestore |
| 15 | Rete | `rete.py` | + topic `soglie` |
| 16 | Logica della cassaforte | `cassaforte.py` | + comandi `soglia:` / `soglie`; `main.py` diventa completo |
| — | **Collaudo su banco** | | tutto insieme, taratura delle soglie iniziali con i valori veri |

### Soglie dinamiche: come le realizzo
- **`soglie.py` → classe `GestoreSoglie`** (stile gestore del Mini project):
  - un dizionario `nome → valore`, con valori iniziali e limiti `(min, max)` presi da `config.py`;
  - `carica()` legge `soglie.json` dalla flash con `ujson` (se manca o è rotto usa i valori di `config.py`);
  - `imposta(nome, valore)` controlla nome e limiti, salva su `soglie.json`, restituisce `True/False`;
  - `valore(nome)` e `__str__` per stamparle; `come_dizionario()` per pubblicarle in MQTT.
- **Soglie gestite:** `luce_lux` (margine sopra il riferimento), `scossa_g`, `letture_scossa`, `umidita`,
  più `durata_sirena_ms` e `timeout_inattivita_ms`. (Una soglia di temperatura si aggiunge solo se la volete.)
- **Modificabili a runtime:** i componenti non copiano la soglia nel costruttore ma ricevono il gestore e la
  leggono a ogni controllo, così una modifica vale subito, senza riavviare.
- **Auto-tarate:** quando la porta si chiude, dopo l'assestamento, `allarmi.py` misura luce e accelerazione a
  riposo (già fatto per l'MPU, da estendere al TSL2561). L'allarme scatta su
  `misura > riferimento + margine`: la stessa soglia funziona in stanze più o meno illuminate.
- **MQTT:** comando `soglia:<nome>=<valore>` sul topic `comandi`; la scheda risponde pubblicando tutte le
  soglie sul nuovo topic `unisa_iot/g25/inespugnabile/soglie` (retained, così la dashboard le trova
  appena si apre). Comando `soglie` per richiederle. Valore fuori dai limiti → evento `SOGLIA RIFIUTATA`.
- **Tastierino:** `B` (oggi libero) mostra le soglie correnti sul display.

File toccati oltre a `soglie.py`: `bozze/config.py`, `sensore_luce.py`, `sensore_movimento.py`, `allarmi.py`,
`rete.py`, `cassaforte.py`, `main_completo.py`; poi `firmware/README.md` (tabelle File e MQTT).

---

## Fase 2 — Interfaccia web (Node-RED + MQTT)

Stessa regola della Fase 1: un pezzo alla volta, revisione del gruppo, poi il successivo.

1. **Broker e server** — `software/server/`: `docker-compose.yml` e `mosquitto.conf` ripresi da
   `materiale_extra/Docker (Mosquitto + Node-RED)/mosquitto+nodered/`, con utente e password sul broker.
   In `config.py` il broker passa da `broker.hivemq.com` all'IP del PC (ESP32 e PC sulla stessa rete/hotspot).
   Il PIN in `apri:` resta comunque.
2. **Flow Node-RED** — salvato in `software/dashboard/flows.json` (si importa da Node-RED), diviso in pagine:
   - **Stato:** porta, allarme e causa, oggetto nel caveau, tentativi/blocco, ultimo aggiornamento;
   - **Ambiente:** gauge e grafici di temperatura, umidità, lux;
   - **Comandi:** apri con PIN, chiudi, richiedi stato;
   - **Soglie:** slider/campi che mandano `soglia:<nome>=<valore>` e mostrano i valori dal topic `soglie`;
   - **Registro eventi:** tabella degli eventi dal topic `eventi`, con ora.
3. **Aspetto:** tema della Dashboard con i colori di `brand/tokens/tokens.json` e il logo di `brand/assets/logo/`.
4. **Simulatore** (facoltativo ma utile): un piccolo flow o script che pubblica stati finti, per provare la
   dashboard senza la scheda (sul modello di `Codice Python (prof)/MQTT/simulazione.py`).

## Fase 2.1 — Bot Telegram (opzionale)
- Nodo `node-red-contrib-telegrambot` nello stesso flow: **il firmware non cambia**.
- Notifica automatica a ogni allarme e apertura; comandi `/stato`, `/soglie`, `/chiudi`; `/apri <PIN>` solo
  dalle chat autorizzate (elenco di chat id).
- Il bot lo create voi con BotFather e incollate il token nelle credenziali di Node-RED: il token non va
  nel repository né in chat.

## Fase 3 — Modello 3D e stampa
1. **Subito, in parallelo:** misurare col calibro i pezzi della tabella "Da misurare" di `stampa/README.md`,
   aggiornare i parametri in `genera_monolite.py`, rigenerare STL e render, controllare che il controllo
   collisioni dica tutto `OK`.
2. Stampare i **provini** (incastri, sede del dado, gancio, perno/asola, sportello) e tarare i giochi.
3. Revisione del gruppo sui render e **conferma finale** del modello (v2).
4. Stampa delle parti, montaggio secondo `stampa/README.md`, cablaggio definitivo.
5. Taratura sul pezzo vero: `PASSI_APERTURA`, `PASSI_ACCOSTO`, `VERSO_APERTURA`, angoli del chiavistello, livelli Hall/IR;
   le soglie iniziali si rifanno con la cassaforte chiusa (e restano modificabili dalla dashboard).

## Fase 4 — Video, PowerPoint, guida utente
- **PowerPoint:** problema, architettura (schema a blocchi ESP32 ↔ MQTT ↔ Node-RED ↔ Telegram), componenti,
  firmware a classi, soglie dinamiche, dashboard, modello 3D, costi, demo. Con il brand InESPugnabile.
- **Video:** demo reale (apertura da tastierino e da dashboard, allarme scossa/luce, notifica Telegram,
  modifica di una soglia) più eventuali titoli e grafiche animate.
- **Guida utente:** montaggio, caricamento firmware, uso, comandi MQTT/Telegram, risoluzione problemi.
- Preparazione all'orale: chi spiega cosa, domande probabili sul codice.

---

## Verifica
- **Fase 1:** ogni passo si prova sulla scheda con il `main.py` che cresce di un componente (Thonny); le soglie si provano
  cambiandone una via MQTT (es. MQTT Explorer o Node-RED) e controllando che valga subito e resti dopo il
  riavvio (`soglie.json`). Collaudo finale: tutto il firmware su breadboard, ogni allarme provocato a mano.
- **Fase 2:** dashboard prima col simulatore, poi con la scheda vera; ogni comando della dashboard deve
  produrre l'effetto e l'evento corrispondente.
- **Fase 2.1:** allarme provocato → messaggio Telegram; `/apri` da chat non autorizzata → rifiutato.
- **Fase 3:** controllo collisioni dello script, provini, poi porta che apre e chiude da sola (Hall e conteggio dei passi).
- **Fase 4:** prova generale della presentazione con il video, entro il 28 gennaio.

