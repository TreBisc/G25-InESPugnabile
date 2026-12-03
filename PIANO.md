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

## Funzioni extra (tutte **opzionali**, solo software)

Scelte dal gruppo il 3 dicembre 2026 tra le idee "senza hardware nuovo". Nessuna è obbligatoria: si fanno
**solo se il passo base è approvato e c'è tempo**, e nessuna deve rallentare le fasi principali.
Quelle nel firmware entrano come **sotto-passo facoltativo** del passo indicato (i passi 1–8 già approvati
non si toccano); le altre stanno in Node-RED.

| # | Funzione | Dove | Cosa fa |
|---|---|---|---|
| 1 | **PIN anti-rapina** | firmware, passi 13 (`gestore_pin.py`) e 15 (`rete.py`); Telegram | un secondo PIN (es. il PIN vero con l'ultima cifra +1) apre normalmente, ma pubblica in silenzio l'evento `APERTURA SOTTO MINACCIA`: niente buzzer, niente scritta sull'OLED. Node-RED manda subito l'avviso su Telegram |
| 4 | **Codici ospite a tempo** | Fase 2.1 (`/ospite 2h`) + firmware, passi 13 e 16 | Node-RED genera un codice di 6 cifre e lo manda con `ospite:<codice>,<durata_s>`; la scheda lo accetta **una sola volta** ed entro la scadenza, poi lo cancella. Evento `APERTURA OSPITE` |
| 6 | **Avviso "cassaforte scollegata"** | firmware, passo 15 (`rete.py`); Telegram | *last will* MQTT: topic `.../connessione` retained, `online` alla connessione, `offline` pubblicato dal broker se la scheda sparisce. Node-RED avvisa su Telegram dopo 1 minuto offline (possibile sabotaggio) |
| 7 | **Tipo di attacco dall'MPU-6050** *(forse, da valutare al passo 9)* | firmware, passi 9 e 14 | distingue **colpi** (picchi brevi ripetuti), **trapano** (vibrazione continua) e **sollevamento** (cambia l'inclinazione). La causa dell'allarme diventa `SCOSSA: COLPI / TRAPANO / SOLLEVAMENTO` |
| 9 | **Inventario con l'IR** | firmware, passi 14/16; Node-RED | dopo ogni chiusura confronta l'IR con la chiusura precedente: eventi `OGGETTO PRELEVATO` / `OGGETTO RIPOSTO`. Node-RED tiene il conto: "Cassaforte vuota da 3 giorni" |
| 12 | **Copia digitale 3D** | Fase 2, **per ultima** | nella dashboard il modello STL di `stampa/` mostrato con Three.js (nodo template): lo sportello segue lo stato della porta, il corpo diventa rosso in allarme. Solo se avanza tempo prima del video |
| 13 | **Mappa delle aperture** | Fase 2, pagina *Registro eventi* | griglia giorni × ore con le aperture e cronologia degli allarmi, dai dati del topic `eventi` |
| 14 | **Bot AI su Telegram** | Fase 2.1 (tappa A di [`PIANO_BOT_AI.md`](PIANO_BOT_AI.md)) | domande in testo o vocale ("Perché è suonato l'allarme ieri?") con risposte di Claude, che legge stato ed eventi; riassunto della giornata ogni sera. Nessun hardware |
| 15 | **Si arma da sola quando esci** | Fase 2.1 | Node-RED riceve la posizione del telefono (posizione live di Telegram o un'app come OwnTracks). Fuori casa → modalità `fuori casa`: avviso Telegram a **ogni** apertura e soglie più sensibili (inviate con `soglia:`); al rientro tornano quelle normali |
| 16 | **Chiusura automatica** | firmware, passi 12 (`porta.py`) e 16 (`cassaforte.py`); soglia nuova | porta aperta da troppo tempo → bip sempre più fitti e conto alla rovescia sull'OLED (es. 10 s), poi si chiude da sola. Un tasto qualsiasi rimanda il conto. Il tempo è una soglia dinamica, `chiusura_auto_s` (0 = disattivata), modificabile da dashboard. Evento `CHIUSURA AUTOMATICA` |
| 17 | **Menu sull'OLED dal tastierino** | firmware, passo 16 (usa display e tastierino già approvati) | con la cassaforte aperta, un tasto lettera apre il menu: **cambio PIN** (chiede il PIN vecchio, poi il nuovo due volte), **volume** del buzzer (il `volume` di `buzzer.py`), **luminosità** del display (`contrast()` del driver SSD1306), **lettura delle soglie**. Le impostazioni si salvano in flash come le soglie |
| 18 | **Utenti con PIN personali** | firmware, passo 13 (`gestore_pin.py`); dashboard | ogni utente ha nome e PIN (es. 3–5 utenti in `utenti.json`). `conferma()` restituisce anche **chi** ha aperto: eventi `APERTA DA MARIO`, registro e mappa delle aperture per utente. Gli utenti si aggiungono e tolgono dalla dashboard o dal menu (solo l'utente amministratore) |

**Note:**
- La 1, la 4 e la 18 si scrivono insieme al passo 13: il gestore del PIN riconosce l'utente e il tipo di codice
  (normale, anti-rapina, ospite) e restituisce entrambi. Ogni utente può avere il suo PIN anti-rapina.
- I PIN si salvano in flash come **hash** (`hashlib.sha256` con un sale), non in chiaro: chi legge la flash non li trova.
- La 16 e la 17 riusano il `GestoreSoglie`: `chiusura_auto_s`, volume e luminosità sono valori come gli altri,
  con limiti in `config.py`, salvati e modificabili sia dal menu sia dalla dashboard.
- La 16 non chiude mai se l'IR o il Hall segnalano qualcosa di strano (porta non nella posizione attesa): in quel caso
  avvisa e basta, per non chiudere la porta su una mano.
- La 6 è la più rapida (poche righe in `rete.py`) e conviene farla subito al passo 15.
- La 15 usa le soglie dinamiche già previste: non serve nessun comando nuovo sulla scheda.
- Il secondo PIN, i codici ospite e la posizione del telefono non vanno nel repository né nei log pubblici.

**Verifica:** PIN anti-rapina → porta aperta, nessun segnale sulla cassaforte, messaggio su Telegram; codice
ospite usato due volte → la seconda volta rifiutato, e rifiutato anche dopo la scadenza; scheda staccata →
avviso entro un minuto e mezzo; oggetto tolto e porta chiusa → `OGGETTO PRELEVATO`; porta lasciata aperta → bip, conto alla rovescia e
chiusura, con un tasto il conto riparte; cambio PIN con il PIN vecchio sbagliato → rifiutato; PIN di due utenti
diversi → nel registro compaiono i due nomi.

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

