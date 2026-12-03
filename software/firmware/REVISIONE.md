# Revisione del firmware, un componente alla volta

Il firmware si costruisce a passi, **un componente alla volta**. A ogni passo:

1. si aggiunge la classe del componente nuovo (da `bozze/` a `firmware/`);
2. `config.py` riceve i pin e i valori di quel componente;
3. `main.py` (il programma centrale vero, non un file di prova a parte) aggiunge l'oggetto e le righe che lo
   fanno funzionare, accanto ai componenti già approvati;
4. lo caricate, lo provate, leggete il codice e date l'ok (o chiedete modifiche). Solo dopo si passa al
   componente successivo.

- `firmware/` contiene i file **approvati** e quelli del passo **in prova**.
- Le classi della prof non si copiano a parte: la nostra classe parte dal suo codice e lo sostituisce
  (come per il buzzer). Fanno eccezione le librerie da usare così come sono, cioè `ssd1306.py` per il display.
- `firmware/bozze/` contiene la prima stesura di tutti gli altri file: ogni file esce da lì quando arriva il suo
  passo. `bozze/config.py` e `bozze/main_completo.py` restano come riferimento della versione finale.
- In cima a `main.py` sono scritti i file da caricare, i collegamenti e cosa si deve vedere.

## Come si prova un passo

Con Thonny si caricano sulla scheda i file elencati in cima a `main.py` (mai la cartella `bozze/`), poi si apre
`main.py` **dalla scheda** e si preme Run. I file dei passi precedenti restano sulla scheda: a ogni passo se ne aggiungono uno o due.

## Ordine e stato

| Passo | Componente | File nuovi da caricare | Stato |
|---|---|---|---|
| 1 | Semaforo | `componenti_base.py`, `semaforo.py`, `config.py`, `main.py` | approvato |
| 2 | Buzzer | `buzzer.py` | approvato |
| 3 | Display OLED | `ssd1306.py`, `display_oled.py`, `logo.py` | approvato |
| 4 | Tastierino 4×4 + layout del display | `tastierino.py`, `icone.py`, `display_oled.py` (rifatto) | approvato |
| 5 | PIR, Hall, IR | `sensori_digitali.py` | approvato, **trimmer di PIR e IR da regolare** |
| 6 | Soglie dinamiche | `soglie.py` (nuovo, `GestoreSoglie`) | approvato |
| 7 | DHT22 | `sensore_dht22.py` | approvato |
| 8 | Luce TSL2561 | `sensore_luce.py` (con riferimento a riposo) | **in prova** |
| 9 | Accelerometro MPU-6050 | `sensore_movimento.py` (soglia dal gestore) | bozza |
| 10 | Servo SG90 | `servo.py` | bozza |
| 11 | Stepper 28BYJ-48 | `stepper.py` | bozza |
| 12 | Porta (cerniera + chiavistello) | `porta.py` | bozza |
| 13 | PIN | `gestore_pin.py` (`*` cancella solo l'ultima cifra) | bozza |
| 14 | Allarmi | `allarmi.py` (riferimento + margine, soglie dal gestore) | bozza |
| 15 | Rete Wi-Fi + MQTT | `rete.py` (+ topic `soglie`) | bozza |
| 16 | Logica della cassaforte | `cassaforte.py` (+ comandi `soglia:` e `soglie`, schermate del nuovo layout) | bozza |
| — | Collaudo su banco | tutto insieme, taratura delle soglie iniziali | da fare |

Al passo 16 `main.py` diventa uguale (o quasi) a `bozze/main_completo.py`.

## Soglie dinamiche

Richiesta della prof. Le soglie degli allarmi (luce, scossa, umidità, durata sirena, inattività):

- partono dai valori di `config.py`, ma si **cambiano mentre la scheda è accesa** con il comando MQTT
  `soglia:<nome>=<valore>` (dalla dashboard) e restano salvate in `soglie.json` sulla scheda;
- sono **auto-tarate**: alla chiusura la cassaforte misura luce e accelerazione a riposo, e l'allarme scatta
  quando la misura supera il riferimento più il margine.

Piano completo: [`../../PIANO.md`](../../PIANO.md).

## Passo 1 — Semaforo

File: `componenti_base.py`, `semaforo.py`, `config.py`, `main.py`.

- `componenti_base.py`: le classi base da cui ereditano tutti i componenti, come nel Mini project. In questo
  passo si usa solo `ComponenteDigitale` (un pin in uscita con `accendi()` e `spegni()`); le altre classi
  del file (`ComponenteDigitaleMultiplo`, `SensoreDigitale`, `ComponentePWM`, `ComponenteI2C`) si useranno
  nei passi dei loro componenti, e lì si riguardano.
- `semaforo.py`:
  - `LedStato(ComponenteDigitale)`: un LED che scrive sul pin solo quando lo stato cambia (dal Mini project);
  - `Semaforo`: tre `LedStato`, un colore alla volta, fisso o lampeggiante. `imposta(colore, lampeggia)`
    cambia stato solo se serve (così il lampeggio non riparte da capo), `aggiorna(adesso)` va chiamato a ogni
    giro del ciclo e fa lampeggiare senza `sleep`.
- `config.py`: per ora solo i tre pin e la velocità del lampeggio.
- `main.py`: crea il semaforo e lo fa passare per tutti gli stati che userà la cassaforte, 3 secondi ciascuno.
  La sequenza di prova (`SEQUENZA_PROVA`) verrà tolta quando arriverà la logica della cassaforte.

## Passo 2 — Buzzer

File nuovo: `buzzer.py`. Da sovrascrivere: `config.py`, `main.py`.

`buzzer.py` parte dalla classe `BUZZER` della prof (`8.buzzer.py`) e la sostituisce: stesso PWM con duty a 0
all'avvio, stesse note, frequenza 0 = pausa. Il suo `play()` però suona una melodia aspettando con `sleep_ms`
tra una nota e l'altra, e durante la melodia la scheda non fa nient'altro (tastierino e sensori fermi).

- **Note e suoni:** dalla tabella della prof restano solo le note usate (`A4`, `E5`, `C6`, `E6`, `G6`, `C7`).
  I suoni della cassaforte sono liste di `(frequenza, durata in ms)`: `SUONO_TASTO`, `SUONO_PIN_OK`,
  `SUONO_PIN_ERRATO`, `SUONO_CHIUSURA`, `SUONO_GUASTO`, `SIRENA`.
- **`Buzzer(ComponentePWM)`:** eredita dalla classe base del passo 1, che fa quello che faceva il costruttore
  della prof (PWM sul pin, duty a 0). Suona **una nota per volta senza bloccare**:
  - `suona(suono)` fa partire la prima nota (è un giro del `for` del `play()` della prof);
  - `aggiorna(adesso)`, chiamato a ogni giro del ciclo, prende il posto dello `sleep_ms`: controlla con
    `ticks_diff` se la nota è finita e passa alla successiva;
  - `ferma()` è lo `stop()` della prof (duty a 0) e in più dimentica il suono in corso;
  - `suona_sirena()` suona `SIRENA` ripetendola finché non si chiama `ferma()` o parte un altro suono;
  - `volume` è il duty del PWM mentre suona (512 su 1023, circa metà).
- `config.py`: aggiunti `PIN_BUZZER` e `VOLUME_BUZZER`.
- `main.py`: la sequenza di prova ora ha anche il suono di ogni situazione; nel ciclo si aggiunge
  `buzzer.aggiorna(adesso)` accanto a `semaforo.aggiorna(adesso)`.

Se il buzzer fa solo un "clic" o un suono uguale per tutte le note, è un buzzer **attivo** (suona da solo con
la corrente continua): ditelo, perché per le melodie serve un buzzer **passivo**.

## Passo 3 — Display OLED con il logo

File nuovi: `ssd1306.py`, `display_oled.py`, `logo.py`. Da sovrascrivere: `config.py`, `main.py`.

- `ssd1306.py`: il driver del display della prof (`oled/ssd1306.py`), **identico** all'originale. È una
  libreria (registri e comandi del chip SSD1306), non una classe da riscrivere: si usa così com'è.
  La sua classe `SSD1306_I2C` eredita da `framebuf.FrameBuffer` di MicroPython, per questo ha già
  `fill()`, `pixel()`, `text()`, `hline()`, `blit()`; `show()` manda l'immagine al display.
- `logo.py`: la schermata di avvio già pronta, 128×64 pixel: il simbolo (da `brand/assets/logo/logo-bianco.svg`)
  e sotto il nome `InESPugnabile` in **Manrope 800**, il font del brand, senza sottolineature. Sono 1024 byte
  (8 pixel per byte, 16 byte per riga). Non si scrive a mano: lo genera sul PC
  `software/strumenti/genera_logo_oled.py`. Il simbolo (42 px) è disegnato 16 volte più grande, ridotto e reso
  perfettamente simmetrico, con archi da 3 pixel pieni; il nome è disegnato già alla dimensione del display con
  l'hinting del font, così le aste cadono sulla griglia dei pixel e sono tutte da 2 pixel. Sulla scheda non serve il font.
- `display_oled.py`:
  - `DisplayOLED(ComponenteI2C)`: è il primo componente che usa la classe base I²C del passo 1. Riceve il bus
    `i2c` creato una volta sola in `main.py` (sullo stesso bus arriveranno TSL2561 e MPU-6050);
  - `mostra_logo()`: trasforma i byte di `logo.py` in un `FrameBuffer` e lo copia sul display con `blit()`,
    poi `show()`;
  - `mostra(righe)`: 6 righe di testo alle altezze del Mini project, con una linea sotto il titolo. Ridisegna
    solo se il testo è cambiato, perché `show()` su I²C richiede qualche millisecondo;
  - `accendi()` / `spegni()`: servono per il risparmio energetico (display spento quando nessuno è davanti).
- `config.py`: aggiunti `PIN_SDA`, `PIN_SCL` e `DURATA_LOGO_MS`.
- `main.py`: crea il bus I²C e stampa i dispositivi trovati, mostra il logo per 2,5 s (l'unica attesa con
  `sleep_ms`, solo all'avvio e fuori dal ciclo), poi la sequenza di prova scrive anche sul display;
  nell'ultimo stato il display si spegne e al giro dopo si riaccende.

Se il terminale stampa `Dispositivi I2C trovati: []`, il display non risponde: controllare SDA/SCL (spesso
sono invertiti) e che sia alimentato a 3,3 V.

## Passo 4 — Tastierino 4×4 e nuovo layout del display

File nuovi: `tastierino.py`, `icone.py`. Da sovrascrivere: `display_oled.py` (layout rifatto), `config.py`, `main.py`.

**Come funziona un tastierino a matrice.** 16 tasti con soli 8 fili: 4 righe e 4 colonne. Sotto ogni tasto
una riga incrocia una colonna, e premendo il tasto le due si toccano. Per sapere quale tasto è premuto:

1. tutte le righe stanno alte (1); le colonne sono ingressi con **pull-up interno**, quindi a riposo leggono 1;
2. si porta bassa (0) **una riga alla volta** e si leggono le 4 colonne;
3. se una colonna legge 0, il tasto all'incrocio tra quella riga e quella colonna è premuto;
4. si rimette alta la riga e si passa alla successiva.

Tutto il giro delle 4 righe dura pochi microsecondi e si ripete a ogni giro del ciclo principale.

- `Tastierino4x4(ComponenteDigitaleMultiplo)`:
  - le **righe** sono uscite, quindi le gestisce la classe base del passo 1 (la stessa che userà lo stepper per
    le sue 4 bobine): `self.pins` sono le righe, `scrivi_pattern((1, 1, 1, 1))` le mette tutte alte;
  - le **colonne** sono ingressi con `Pin.PULL_UP`. Per questo non possono stare sui GPIO 34–39, che non hanno
    resistenze interne;
  - `TASTI` è la tabella 4×4 con il simbolo di ogni tasto, nella stessa disposizione del tastierino;
  - `scansiona()` fa il giro delle righe descritto sopra e restituisce il tasto premuto adesso, o `None`;
  - `aggiorna(adesso)` aggiunge il **debounce** come la classe `Pulsante` del Mini project: il contatto di un
    tasto "rimbalza" per qualche millisecondo, quindi un tasto conta solo se resta uguale per 50 ms, e viene
    restituito **una volta sola** per pressione (tenendolo premuto non si ripete).
- `config.py`: aggiunti `PIN_RIGHE`, `PIN_COLONNE` e `DEBOUNCE_TASTI_MS`. GPIO 0 e 2 sono pin di avvio
  dell'ESP32: come colonne con pull-up non danno problemi, basta non tenere premuto un tasto della colonna A–D
  mentre la scheda si accende.
- `main.py`: la sequenza automatica dei passi precedenti non c'è più. Ora comanda il tastierino:
  `tastierino.aggiorna(adesso)` a ogni giro, e `gestisci_tasto(tasto)` quando arriva un tasto nuovo
  (cifre e `*` sul display, `#` verde, `A` chiusa, `B` guasto, `C` allarme, `D` spegne tutto).
  `aggiorna_display()` si chiama a ogni giro senza problemi, perché `DisplayOLED` ridisegna solo se la
  schermata cambia. `*` cancella **solo l'ultima cifra** scritta. Le cifre sono solo una prova: il PIN vero
  arriverà al passo 13 con `gestore_pin.py`, dove le cifre saranno nascoste da pallini.

### Nuovo layout del display

Ispirato al design system (`brand/BRAND.md`): stati sempre con **icona + testo**, linee da 1 pixel, angoli
arrotondati, icone con tratto da 2 pixel, testi in maiuscolo senza accenti. Tutte le schermate hanno la stessa
struttura:

| Zona | Pixel (y) | Contenuto |
|---|---|---|
| Intestazione | 0–11 | simbolo piccolo del logo + titolo dello stato (`CHIUSA`, `PIN`, `APERTA`…) |
| Linea | 13 | separatore da 1 pixel |
| Contenuto | 16–51 | icona 16×16 + una o due righe di messaggio, oppure le caselle del PIN |
| Legenda | 54–63 | barra piena con il testo in negativo: i tasti utili adesso (`* CANC`, `# OK`) |

- `icone.py`: le icone disegnate pixel per pixel come righe di testo (`#` acceso, `.` spento): simbolo piccolo
  del logo (11×12), lucchetto chiuso, lucchetto aperto, avviso, ingranaggio (16×16). Lucchetti, avviso e
  ingranaggio sono le stesse icone incise sul pannello del semaforo.
- `display_oled.py`, cosa cambia rispetto al passo 3:
  - `mostra(righe)` con 6 righe di testo libero è sostituito da due schermate con il layout fisso:
    `mostra_stato(titolo, icona, riga1, riga2, sinistra, destra)` e
    `mostra_pin(cifre, lunghezza_max, nascondi, nota, sinistra, destra)`;
  - `intestazione()`, `legenda()`, `icona()`, `riquadro()` (rettangolo con angoli arrotondati) e
    `testo_centrato()` sono i pezzi con cui sono costruite le schermate;
  - in `mostra_stato` icona e testo si centrano nello spazio libero, che cambia se c'è la legenda;
  - in `mostra_pin` ogni cifra ha la sua casella; la prossima da riempire ha una barretta (il cursore).
    Con `nascondi=True` al posto della cifra c'è un pallino;
  - come prima, si ridisegna solo se la schermata è cambiata.
- `config.py`: aggiunto `LUNGHEZZA_MAX_PIN = 8` (una casella per cifra).

**Se un tasto dà il simbolo sbagliato:** se le righe sono invertite con le colonne, premendo `2` esce `4`;
se è invertito l'ordine dei fili, i simboli sono scambiati a specchio. Basta cambiare l'ordine dei numeri in
`PIN_RIGHE` / `PIN_COLONNE` in `config.py`, senza toccare i fili.

## Passo 5 — PIR, Hall e IR

File nuovo: `sensori_digitali.py`. Da sovrascrivere: `config.py`, `main.py`.

I tre moduli rispondono tutti con un solo filo, 0 o 1, quindi ereditano dalla stessa classe base `SensoreDigitale`
(in `componenti_base.py`, già sulla scheda dal passo 1: **è il momento di leggerla**).

- `SensoreDigitale`: `leggi()` trasforma il valore del pin in `True`/`False` tenendo conto di `attivo_basso`;
  `aggiorna()` salva lo stato e restituisce `True` **solo quando cambia**.
- `SensoreHall.porta_chiusa()`, `SensoreIR.ostacolo()`, `SensorePIR.movimento()`: lo stesso stato con un nome
  che dice cosa significa.
- `config.py`: aggiunti `PIN_HALL`, `PIN_IR_OGGETTO`, `PIN_PIR`, i tre `..._ATTIVO_BASSO` e `TIMEOUT_INATTIVITA_MS`.
- `main.py`:
  - `stato` (situazione della cassaforte, decide il semaforo) e `schermata` (cosa c'è sul display) sono ora
    due variabili separate, così scrivendo il PIN il semaforo non cambia;
  - `leggi_sensori()`: il Hall decide `CHIUSA`/`APERTA`, tranne durante un allarme;
  - `sveglia()` e `controlla_inattivita()`: il risparmio energetico vero, con il PIR. `D` non spegne più, mostra
    la schermata `SENSORI`; `A` torna allo stato vero della porta.

### Collegamenti

| Modulo | Alimentazione | Uscita |
|---|---|---|
| Hall HW-484 | 3V3 | `D0` → GPIO 34 |
| IR HW-201 | 3V3 | `OUT` → GPIO 36 (scritto **VP** sulla EVA-ZM1) |
| PIR HC-SR501 | 5V | `OUT` → GPIO 39 (scritto **VN**) |

`VP` e `VN` sono ingressi, non alimentazioni. Hall e IR **mai a 5V**: la loro uscita salirebbe a 5 V sul pin.

### Regolazioni

- **Hall:** girare il trimmer finché il LED del segnale cambia solo col magnete vicino (3–4 mm, come nel modello).
  Il sensore distingue i due poli: se non sente il magnete, **girare il magnete**. Segnate il lato giusto
  prima di montarlo nella porta. Le schede di moduli simili (KY-024) danno 1 col magnete, quindi
  `HALL_ATTIVO_BASSO = False` (la prima bozza aveva `True`): se sul terminale col magnete si legge
  `Porta chiusa: NO`, mettere `True`.
- **IR:** trimmer in modo che veda l'oggetto ma non la parete opposta (portata sotto i 7 cm). Gli oggetti neri
  riflettono poco e si vedono meno.
- **PIR:** dopo l'accensione serve circa un minuto di assestamento, in cui può segnalare movimenti a caso. Trimmer del
  tempo al minimo e ponticello su `H` (l'uscita resta alta finché c'è movimento).
- **Pin non collegato:** 34, 36 e 39 non hanno resistenze interne; senza modulo leggono valori a caso.

### Da verificare prima del passo 11 (stepper)

Il modulo ESP32-WROOM-32SE della EVA-ZM1 contiene un chip di sicurezza ATECC608A su I²C. Potrebbe essere collegato
ai GPIO 16 e 17, previsti per `IN1` e `IN2` dello stepper. **Non confermato:** guardare schema e tabella dei pin nel
datasheet Espressif del modulo prima di cablare l'ULN2003.

## Passo 6 — Soglie dinamiche

File nuovo: `soglie.py`. Da sovrascrivere: `config.py`, `main.py`. Nessun componente nuovo.

- `GestoreSoglie`: parte da `SOGLIE` in `config.py` (`nome: (iniziale, minimo, massimo)`);
  - `imposta(nome, valore)` controlla nome e limiti, cambia il valore e lo salva in `soglie.json`; restituisce `True`/`False`;
  - `valore(nome)` si chiama **a ogni controllo**, senza copiare la soglia: così una modifica vale subito;
  - `carica()` rilegge il file all'avvio; se manca o è rovinato restano i valori di `config.py`.
- Soglie di adesso: `timeout_inattivita_ms` (al posto di `TIMEOUT_INATTIVITA_MS`) e `durata_sirena_ms`.
  Umidità, luce e scossa si aggiungono ai passi 7, 8 e 9 insieme ai sensori.
- `main.py`: `B` mostra le soglie (non prova più il `GUASTO`, che tornerà con la porta al passo 12). `leggi_comando()`
  legge la Shell di Thonny senza bloccare e `gestisci_comando()` esegue `soglie` e `soglia:<nome>=<valore>`,
  lo stesso formato che arriverà via MQTT. `aggiorna_sirena()` ferma la sirena dopo la durata scelta.
- Il valore in `soglie.json` **vince** su `config.py`: per tornare ai valori iniziali, cancellare il file dalla scheda.

## Passo 7 — DHT22

File nuovo: `sensore_dht22.py`. Da sovrascrivere: `config.py`, `main.py`.

Collegamenti: `+` → 3V3, `OUT` → GPIO 4, `-` → GND, seguendo le scritte sul modulo. Il sensore nudo a 4 piedini
vuole anche una resistenza da 10 kΩ tra dato e 3V3 (sui moduli con la schedina di solito c'è già).

- `SensoreAmbientale` e `SensoreDHT22` vengono dal Mini project. Due differenze:
  - si cattura `Exception` e non solo `OSError`: se i dati arrivano rovinati la libreria `dht` lancia
    `Exception("checksum error")`, che con il solo `OSError` fermerebbe tutto il programma;
  - dopo 3 letture sbagliate di fila temperatura e umidità tornano `None`, così non resta sul display un valore vecchio.
- **`measure()` ferma la scheda per circa 270 ms** (250 + 18 ms di attesa dentro la libreria). Per questo
  `leggi_ambiente()` in `main.py` legge ogni 10 s e solo se il buzzer tace e il tastierino è fermo da 3 s. Resta un caso
  raro: un primo tasto premuto proprio durante la lettura può andare perso, basta ripremerlo.
- `config.py`: aggiunti `PIN_DHT22`, `INTERVALLO_DHT22_MS`, `PAUSA_TASTI_MS`, `MARGINE_UMIDITA` e la soglia `umidita`
  (70 %, da 20 a 95). Il `soglie.json` già sulla scheda va bene così: la soglia nuova parte dal valore di `config.py`.
- `controlla_umidita()`: sopra la soglia il display avvisa `UMIDITA ALTA`. È un avviso, non un allarme: niente sirena e semaforo
  invariato. Si spegne quando l'umidità scende 2 punti sotto la soglia, così non va e viene vicino al limite.
- Display: `D` alterna `SENSORI` e `AMBIENTE`, `B` alterna le due pagine delle soglie.

**Da ricordare ai passi 11 e 16:** il DHT22 non va letto nemmeno mentre lo stepper gira, altrimenti la porta si ferma
per 270 ms. `bozze/cassaforte.py` oggi lo legge sempre: va adattata, insieme ai controlli di `leggi_ambiente()`.

## Passo 8 — Luce TSL2561 e riferimento a riposo

File nuovo: `sensore_luce.py`. Da sovrascrivere: `config.py`, `main.py`.

Collegamenti: `VCC` → 3V3 (mai 5V), `GND` → GND, `SDA` → GPIO 21 e `SCL` → GPIO 22, **gli stessi fili del display**.
`ADDR` e `INT` scollegati. È il secondo dispositivo sul bus I²C: ognuno risponde solo al suo indirizzo (`0x39` e `0x3C`).

- `SensoreLuceTSL2561(ComponenteI2C)`: nei materiali del corso non c'è una classe per questo sensore, quindi registri e
  formula dei lux vengono dal datasheet. È il primo componente che usa `scrivi_registro()` e `leggi_registri()` della classe base.
  - Ha due fotodiodi: canale 0 (visibile + infrarosso) e canale 1 (solo infrarosso). Dal rapporto tra i due si ricavano i lux.
  - Guadagno 16× e misura da 402 ms, adatti al buio. Con molta luce il canale si **satura** (65535) e la formula darebbe
    pochi lux: in quel caso si restituisce `LUX_MAX` (2000).
  - Dopo un errore `avvia()` riconfigura il sensore: se ha perso l'alimentazione riparte spento e leggerebbe sempre buio.
  - `calibra()` salva la luce di adesso come riferimento; `luce_entrata(margine)` confronta la misura con riferimento + margine.
- **Auto-taratura** in `main.py`: quando la porta si chiude `avvia_taratura()` butta il riferimento vecchio; dopo
  `ASSESTAMENTO_MS` (1,5 s) `controlla_luce()` ne misura uno nuovo, poi sorveglia. Con porta aperta non si sorveglia.
- `attiva_allarme(causa, adesso)`: un punto solo da cui partono tutti gli allarmi (`LUCE`, e `PROVA` con il tasto `C`).
  La causa si legge sul display. `A` spegne l'allarme e rifà la taratura.
- `config.py`: aggiunti `INDIRIZZO_TSL2561`, `INTERVALLO_LUCE_MS`, `ASSESTAMENTO_MS` e la soglia `luce_lux`
  (lux **in più** del riferimento: 5, da 0,5 a 1000).
- Display: `D` scorre `SENSORI`, `AMBIENTE`, `LUCE IN LUX`; la pagina `SOGLIE 2` mostra anche la luce.

**Limite da conoscere:** se la porta si chiude con il caveau già illuminato, quella luce diventa il riferimento.
**Al passo 14** `bozze/allarmi.py` va adattata: oggi confronta i lux con una soglia fissa, senza riferimento né `GestoreSoglie`.
