# Stampa — Monolite (proposta A)

Cassaforte stampabile in 3D, versione **Monolite**: corpo nero, porta bianca a battente aperta dallo
stepper, simbolo nero centrato sulla porta, fascia comandi fissa in alto con semaforo, display, buzzer,
PIR e tastierino. Alimentata a batteria 9V. L'elenco dei componenti con foto e funzione è in
[`../hardware/componenti.html`](../hardware/componenti.html). Le proposte di partenza sono in
[`proposte-modello-3d.html`](proposte-modello-3d.html).

Questa è la **versione 2**, divisa per il piatto 180 × 180 della **Bambu Lab A1 mini** e con la meccanica
ricalcolata (vedi [Verifica meccanica](#verifica-meccanica)). Passa tutti i controlli geometrici, ma le quote dei
componenti sono nominali. Prima di stampare il corpo vanno misurati i pezzi veri (vedi
[Da misurare col calibro](#da-misurare-col-calibro)).

## Rigenerare il modello

Tutto il modello nasce da uno script parametrico: ogni quota è una variabile in cima al file.

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python stampa/cad/genera_monolite.py
```

Poi i due controlli della meccanica (il secondo non ha bisogno di Blender):

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b stampa/cad/monolite.blend --python stampa/cad/verifica_meccanica.py
```

```bash
python3 stampa/cad/calcoli_meccanica.py
```

Lo script principale produce:

| File | Cosa contiene |
|---|---|
| `cad/monolite.blend` | Modello assemblato, con i componenti elettronici di riferimento |
| `stl/*.stl` | Una parte per file, già orientata per la stampa |
| `stl/provini/*.stl` | Ritagli delle parti vere per provare gli incastri (27 g in tutto) |
| `cad/render/*.png` | Render di controllo (assemblato, fronte, porta aperta, sezione, retro, esploso) |

In console stampa anche un **controllo collisioni**: per ogni coppia di parti calcola il volume che
si sovrappone, e controlla la porta aperta a 0°, 20°, 45°, 70° e 90°. Tutte le righe devono dire `OK`.

## Parti

Ogni parte è di un solo colore. Tutte stanno nel piatto della A1 mini (180 × 180 × 180). I grammi sono stimati
(2 perimetri, strati pieni, riempimento 15%): lo slicer darà il valore esatto.

| Parte | Colore | Ingombro di stampa (mm) | Sul piatto | Grammi |
|---|---|---|---|---|
| `corpo_basso` | nero | 174 × 128 × 150 | faccia frontale | 218 g |
| `corpo_alto` | nero | 174 × 90 × 150 | faccia frontale | 127 g |
| `paratia_bassa` | nero | 170 × 105 × 50 | lato caveau | 44 g |
| `paratia_alta` | nero | 170 × 100 × 50 | lato caveau | 38 g |
| `coperchio_basso` | nero | 170 × 97 × 2 | faccia esterna | 25 g |
| `coperchio_alto` | nero | 170 × 108 × 7 | faccia esterna | 29 g |
| `giunto_coperchio` | nero | 140 × 18 × 2 | piatto | 6 g |
| `porta` | bianco | 140 × 96 × 34 | faccia frontale | 51 g |
| `pannello_interfaccia` | nero | 140 × 89 × 22 | faccia frontale | 32 g |
| `staffa_stepper` | nero | 38 × 38 × 21 | capovolta | 10 g |
| `simbolo` | nero | 32 × 40 × 4 | piastrina, rilievi in alto | 3 g |
| `sportello_batteria` | nero | 54 × 21 × 1,6 | faccia esterna | 2 g |
| `chiavistello` | nero | 29 × 12 × 4,5 | piatto | 1 g |

Totale circa **587 g** (627 g con brim, supporti e scarti): 536 g di nero e 51 g di bianco.

### Perché dividere e non rimpicciolire

L'elettronica non si può scalare: breadboard 165 mm, pannello con tastierino 88 mm, batteria, motori. Un modello
alto meno di 180 mm lascerebbe una porta di circa 60 mm. Quindi: larghezza da 180 a **174 mm** (3 mm liberi per
lato, posto per il brim) e **tagli orizzontali** in tre parti. I tre tagli sono a quote diverse (corpo 120 mm,
paratia 108, coperchio 100), così ogni pezzo scavalca la giunzione degli altri.

Tutta la meccanica (perno, stepper, servo, battute, sensore Hall) sta nel **solo `corpo_basso`**: la precisione
della porta non dipende dall'incollaggio.

| Giunzione | Come si unisce |
|---|---|
| Corpo | Linguette interne di 8 mm che si infilano nel pezzo alto, più colla |
| Paratia | Niente colla: due pezzi separati, premuti contro le battute dal coperchio |
| Coperchio | Testa a testa, con `giunto_coperchio` incollato dietro |

**Colla:** epossidica bicomponente da 5 minuti (tempo per allineare) oppure cianoacrilato in gel. Carteggiare le due
superfici. La fuga a V sulla linea di giunzione è voluta: la nasconde e raccoglie un po' di colla.

### Stampa sulla A1 mini

- PLA, strato 0,20, ugello 0,4, **3 perimetri** per `corpo_basso`, `porta`, `chiavistello` e `staffa_stepper` (2 per il resto).
- `corpo_basso` e `corpo_alto`: brim di 3 mm, parete esterna non oltre 100 mm/s. Sono pareti da 1,6 mm alte 150 mm su un
  piatto che si muove. Centrare il pezzo: non ruotarlo e non scalarlo.
- **Supporti** ad albero, *solo dove servono* (dipinti a mano):
  - `corpo_basso`: sotto la faccia frontale della colonna del servo. **Non** dentro la slitta del servo né nelle sedi dei dadi: lì sono ponti.
  - `corpo_alto`: sotto le due strisce verticali che fanno da battuta al pannello (2 mm di sbalzo a 3 mm dal piatto).
  - Le altre parti senza supporti.
- `chiavistello` al 100% di riempimento.

## Costo

Con PLA a circa 20 €/kg il materiale usato costa **circa 12 €** (da 9 a 15 € tra marche economiche e
di fascia alta). La corrente aggiunge circa 1 € per 15–30 ore di stampa, secondo la stampante.

La spesa vera dipende dalle bobine che dovete comprare, perché si comprano intere:

| Scelta | Bobine | Spesa iniziale indicativa |
|---|---|---|
| Nero + bianco (scelta attuale, simbolo nero) | 2 | circa 40 € |
| Nero da 1 kg + bianco in bobina piccola da 250 g | 2 | circa 30 € |
| Con il simbolo blu (`SIMBOLO_COLORE = "blu"`) | 3 | circa 55–60 € |

Il simbolo nero su porta bianca è la variante monocroma del brand (`logo-inchiostro`). Le bobine
avanzano per i provini e per ristampare i pezzi piccoli.

### Cosa è stato alleggerito

Rispetto alla prima stima (circa 645 g) il modello era sceso a 568 g; divisione e rinforzi della v2 lo portano a 587 g:

- pareti del corpo da 1,6 mm (4 linee con ugello da 0,4), fondo da 2 mm, soffitto del caveau da 2 mm;
- profondità da 170 a 150 mm: il caveau resta profondo circa 80 mm e largo 172 mm all'interno;
- porta con pelle e pareti da 1,6 mm e nervature meno profonde;
- paratia da 1,6 mm, ingrossata solo attorno al DHT22;
- coperchio posteriore da 1,6 mm con 36 feritoie, che ventilano anche il vano;
- porta più bassa (96 mm) per far posto a tastierino e PIR nella fascia, senza allungare la scatola;
- colonna del servo solo attorno al servo, con una canalina per il cavo.

Altre leve, se serve risparmiare ancora: una versione più piccola in larghezza e altezza (circa 160 × 190)
toglierebbe altri 60–70 g, ma riduce il caveau. Le misure sono parametri (`W`, `H`, `D`) ma alcune
posizioni interne vanno ricalcolate.

## Viteria

Un solo formato, **M3**:

- 7 viti M3 × 10 a testa cilindrica (ISO 4762): 4 sul coperchio posteriore, 2 sulla staffa dello stepper, 1 come perno della porta;
- 6 dadi M3, inseriti di lato in sedi esagonali stampate.

Lo sportello della batteria si toglie senza attrezzi: entra a scatto e si apre con l'unghia.

Tutto il resto si monta senza viti: pannello a scatto, schedine su pioli stampati, simbolo inserito da dietro nella
porta, servo in una slitta a T, ESP32 su breadboard (adesivo) e driver su pioli, paratia tenuta dalle
colonnine del coperchio. Le viti fornite con servo e display non servono.

## Fronte

Il pannello interfaccia (140 × 88 mm) è diviso in due colonne:

- **sinistra**, dall'alto: il modulo semaforo con le icone incise sopra i LED; il display OLED accanto alla
  griglia ad archi del buzzer; in basso la cupola del PIR;
- **destra**, lo spazio piano per il tastierino a membrana 4×4 adesivo (69 × 77 mm). Il flat passa in
  un'asola nascosta sotto il bordo basso del tastierino.

| LED | Icona | Significato |
|---|---|---|
| Verde | lucchetto aperto | cassaforte aperta |
| Giallo | ingranaggio | si sta aprendo, oppure problema meccanico |
| Rosso | lucchetto chiuso | cassaforte chiusa |

Il modulo semaforo ha i LED in ordine rosso, giallo, verde: va montato **ruotato di 180°** (connettore a
sinistra, visto da davanti) per leggere verde, giallo, rosso. I LED sporgono dal pannello di circa 3 mm.

Il caveau è largo 170 mm, profondo circa 80 mm e alto circa 100 mm (porta alta 96 mm).

## Dove va ogni componente

| Componente | Posizione |
|---|---|
| Modulo semaforo | Pannello in alto a sinistra, su 2 distanziali con piolo |
| OLED 0,96" | Pannello, colonna sinistra, finestra 24 × 13 mm, PCB su 4 pioli |
| Buzzer Ø12 | Pannello, dietro la griglia ad archi accanto al display |
| PIR HC-SR501 | Pannello in basso a sinistra: cupola nel foro Ø23,5, scheda su 2 distanziali |
| Tastierino 4×4 | Pannello, metà destra; il flat entra nella fascia |
| Stepper 28BYJ-48 | Fascia, in alto a sinistra: il suo albero è l'asse della cerniera |
| Servo SG90 | Colonna nel montante destro del caveau; il chiavistello entra nel riscontro sul retro della porta |
| Sensore Hall HW-484 | Schedina nella culla della fascia; il sensore 49E passa dal foro nel soffitto, con la faccia verso il magnete (a 3–4 mm dal suo bordo) |
| Magnete Ø18 × 4 | Nella porta, angolo in alto a destra, appoggiato alla pelle frontale |
| IR HW-201 | Oggetto nel caveau: paratia in basso, lato vano, LED nei fori verso il caveau (portata sotto i 7 cm) |
| DHT22 | Paratia, con griglia verso il caveau |
| TSL2561 (GY-2561) | Paratia, lato vano, sensore rivolto alla finestra verso il caveau |
| MPU-6050 (GY-521) | Paratia, lato vano, su 2 pioli (rigido col corpo) |
| EVA-ZM1 + HW-131 | Sulla breadboard da 830 punti, in alto sulla paratia; foro nel coperchio davanti all'interruttore dell'HW-131 |
| ULN2003 | Paratia, lato vano, su 4 pioli |
| Batteria 9V | Fondo del vano, su due slitte, dietro lo sportello |
| Pulsante di reset | Sede incassata nel coperchio, si preme con una punta dal foro Ø3,5 |

I cavi non passano mai dalla porta: sulla porta c'è solo il magnete. I cavi della fascia arrivano al
vano dalla finestra in alto nella paratia.

**Batteria:** una 9V alcalina con ESP32 in Wi-Fi, stepper e servo dura poche ore. Nel firmware conviene
togliere corrente alle bobine dello stepper quando è fermo. Il regolatore dell'HW-131 scalda passando
da 9 a 5 V. Con lo stesso vano si può usare una 9V ricaricabile al litio.

## Montaggio

L'ordine conta: ogni passo è stato simulato da `verifica_meccanica.py`.

1. **Servo e chiavistello sul banco.** Squadretta a un braccio incollata nella sede del chiavistello. Con il servo
   a **0°** (da programma) montare la squadretta col chiavistello **verticale, verso l'alto**: a 90° deve puntare
   verso sinistra (visto dal davanti). Vite centrale dal foro.
2. Infilare servo e chiavistello insieme nella slitta, da sinistra. Il cavo esce in alto e sale nella canalina.
   Poi la **spina**: 15 mm di filamento da 1,75 nel forellino sopra la colonna. Impedisce al servo di sfilarsi.
   Il chiavistello va montato **prima**: a servo inserito la vite non si raggiunge più.
3. **Porta:** magnete nell'anello (senza colla finché non si è provata la polarità, vedi sotto), simbolo da dietro.
   Chiavistello verticale, porta dritta dal davanti nel vano.
4. **Perno:** vite M3 × 10 da sotto il fondo. La sua punta porta la porta: avvitando sale, svitando scende.
   Regolarla con lo stesso spazio sopra e sotto (circa 0,8 mm).
5. **Stepper** dall'alto, coi pioli nei fori delle orecchie. I piatti dell'albero devono combaciare con la sede: far girare
   il motore da programma, oppure ruotare un po' la porta, **senza forzare**. Poi la staffa con 2 viti M3.
6. Provare porta e serratura **adesso**, col corpo ancora aperto sopra.
7. Sensore Hall nella culla. Incollare `corpo_alto`: i due pezzi con la faccia frontale su un piano (vetro), così il
   fronte viene a filo; nastro di carta finché asciuga.
8. Pannello con semaforo, OLED, buzzer e PIR a scatto dal davanti; tastierino incollato col flat nell'asola.
9. **Paratia bassa** dal retro, tenuta sollevata di circa 11 mm (scavalca le slitte della batteria), poi abbassata
   contro le battute. **Paratia alta** dritta dal retro, con breadboard, EVA-ZM1 e HW-131.
10. Coperchio: i due pezzi a faccia in giù sul piano, `giunto_coperchio` incollato sopra. Poi 4 viti M3.
11. Batteria sulle slitte, sportello a scatto.

Per togliere il pannello si spingono i 4 ganci dall'interno, passando dal vano posteriore.

## Verifica meccanica

### Errori trovati nella v1 (e corretti)

| Problema | Effetto | Correzione |
|---|---|---|
| Il chiavistello ruota, ma la finestra del riscontro era chiusa sopra e sotto | **Serratura bloccata**: urtava già a 5° e fino a 30°. Il vecchio controllo provava solo 0° e 90° | Finestra alta: il chiavistello esce ruotando verso l'alto, senza toccare |
| Mancava la cupola degli ingranaggi dell'SG90 (circa 4,4 mm) | Il chiavistello non si poteva montare | Servo arretrato di 6 mm |
| L'albero del 28BYJ-48 ha i piatti solo negli ultimi 6 mm | Non entrava fino in fondo nella porta | Sede tonda in alto, a D in basso |
| Perno inferiore in un'asola aperta davanti | La porta poteva sfilarsi in basso | Vite M3 da sotto, che regola anche l'altezza |
| Gioco sotto la porta di 0,6 mm, quasi tutto consumato dai giochi del perno | Possibile sfregamento dal lato maniglia | Gioco 0,8, perni più precisi, altezza regolabile |
| La paratia urtava torrette delle viti e slitte della batteria | **Non si montava** | Angoli tagliati, torrette allungate, due pezzi |
| Il cavo del servo esce dal lato dell'albero, la canalina era dall'altro | Cavo schiacciato | Servo girato |
| Niente teneva il servo nella slitta, e il motore sulla sua sede | Serratura e porta con gioco | Spina di filamento, pioli nelle orecchie |
| Ganci del pannello corti | Deformazione 1,7%: rischio rottura | Bracci più lunghi: 0,8% |

### Risultati (geometria)

- Porta 0–90° a passi di 1°: nessun contatto, gioco minimo 0,60 mm. Primo contatto col telaio a 94°.
- Chiavistello su tutta la corsa: gioco minimo circa 0,6 mm. Porta chiusa: si ferma tra 0,3° e 0,5° se la si tira.
- Porta inclinata al massimo dei giochi: cala di 0,38 mm, ne ha 0,8. Nessun contatto né con telaio né con chiavistello.
- Tutti i percorsi di montaggio sono liberi; ogni pezzo è un solo corpo chiuso.

### Risultati (forze)

| Cosa | Serve | Disponibile | Margine |
|---|---|---|---|
| Stepper, porta in movimento, in piano | 0,9 mN·m | 15,6 | 17× |
| Stepper, partenza secca a 3 ms per passo | 10,5 mN·m | 15,6 | 1,5× |
| Stepper, partenza secca a **5 ms** per passo | 6,6 mN·m | 23,4 | **3,5×** |
| Servo, chiavistello libero | 0,15 mN·m | 157 | oltre 1000× |
| Servo, porta che preme con 5 N sul chiavistello | 58 mN·m | 157 | 2,7× |
| Strappo sulla serratura chiusa | – | circa 45 N | – |

Le ipotesi sono in `calcoli_meccanica.py` e sono prudenti (tensione ridotta dall'ULN2003, attrito 0,4, valore più basso
tra i datasheet dell'SG90). La partenza secca in 20 ms è una stima, non una misura.

### Da impostare nel firmware

- `INTERVALLO_STEPPER_MS = 5`, già impostato nella bozza (era 3): l'apertura dura circa 5 secondi, il margine più che raddoppia.
- Angoli del servo: 0 aperto, 90 chiuso, come già sono.
- **Polarità del magnete:** il campo sul sensore è circa 66 mT a porta chiusa e cambia segno dopo circa 4° (fino a 10 mT,
  a 8°). Con il magnete girato il sensore scatterebbe a porta socchiusa invece che chiusa. Se succede, girarlo, poi incollarlo.
- Il Hall scatta intorno a 2–3° dalla chiusura: i 60 passi di `PASSI_ACCOSTO` (5,3°) bastano.
- Tra sede a D e ingranaggi ci sono alcuni gradi di gioco: dopo 1024 passi la porta sarà aperta circa 85°, non 90. Va bene così.

### Provini, prima del corpo

Costano 27 g e circa un'ora e mezza di stampa, il corpo basso 218 g. Con i pezzi veri in mano:

| Provino | Cosa deve succedere | Se no, cambiare |
|---|---|---|
| `1` + stepper | L'albero entra a mano fino in fondo, senza ballare | `SHAFT_SLOT`, `SHAFT_HOLE_R` |
| `2` + stepper | Orecchie sui pioli, motore appoggiato in piano | `ST_PEG_R` |
| `3` e `4` + vite M3 × 10 | La vite si filetta nel `3` e gira libera nel `4` | `HINGE_TAP_R`, `HINGE_DOOR_R` |
| `5` + servo con chiavistello | Il servo entra senza forzare, la spina lo blocca | `SV_*` |
| `5` e `6`, misura col calibro | Chiavistello a 7,2 mm dalla faccia della colonna (dietro) | `SV_FACE_Y` |
| `7` e `8` | La linguetta entra a mano e le facce restano a filo | `LAP_G` |

## Cosa è cambiato rispetto alla proposta A

- **Fotoresistenza e DHT22 dentro il caveau**, sulla paratia: nessun cavo attraversa la cerniera.
- **Fascia più alta con il tastierino**, porta più bassa; LED verde, giallo, rosso in alto a sinistra.
- **Simbolo nero centrato** sulla porta.
- **Componenti reali:** modulo semaforo al posto dei LED sciolti (niente più pezzo dei diffusori),
  TSL2561 al posto della fotoresistenza, sensore Hall con magnete al posto del contatto MC-38,
  PIR sul fronte, IR nel caveau, MPU-6050, batteria 9V con sportello, pulsante di reset. L'HC-SR04 non si usa.
- **Paratia alta fino al cielo**, con finestra per i cavi della fascia.
- **Porta 140 mm** (più stretta della bozza): le orecchie dello stepper devono stare dentro la parete.
- **Lato cerniera a spigolo vivo** con smusso a 45° e retro arrotondato. Gli angoli tondi da quel lato
  bloccavano la rotazione; il lato maniglia resta con raggio 8.
- **Apertura massima 90°**: verso i 94° la porta tocca il telaio. Va impostata come fine corsa nel firmware.
- **Tolto l'IR vicino alla porta** (fori nella cornice, guide della schedina e passaggio del cavo). La porta chiusa
  la sente il sensore Hall; i 90° si contano in passi dello stepper a partire da lì.
- **Battuta della porta chiusa:** due cunei a 45° nella cornice, lato maniglia, sopra e sotto il chiavistello.
  Fermano la porta a filo (gioco `STOP_G` di 0,3 mm), così il chiavistello entra sempre. Si stampano senza supporti.
- **Pareti da 1,6 mm** e profondità di 150 mm per risparmiare filamento (vedi [Costo](#costo)).

## Da misurare col calibro

Le quote sono parametri in cima a `cad/genera_monolite.py`. Quelle da verificare per prime:

| Parametro | Cosa misurare | Valore attuale |
|---|---|---|
| `TL_*` | Semaforo: diametro e passo dei LED, scheda, fori della croce | LED Ø8, passo 12, barra 40 × 12,5 |
| `PIR_*` | HC-SR501: scheda, cupola, interasse fori | 32 × 24, Ø23, fori a 28 |
| `MAG_D`, `MAG_T` | Magnete | Ø18 × 4 |
| `HALL_PCB` | Schedina HW-484 | 15 × 36 |
| `IR_PCB`, `IR_LED_DZ` | Schedina HW-201 e distanza dei LED | 31 × 14, LED a ±4 |
| `TSL`, `MPU` | GY-2561 e GY-521, con posizione dei fori | 19 × 13,5 · 21 × 16 |
| `HW_SW` | Posizione dell'interruttore dell'HW-131 vista dal retro | (66, 142) |
| `BB` | Breadboard (830 o 400 punti) | 165 × 55 |
| `RESET_POS` | Pulsante di reset (sede per un 6 × 6) | 6 × 6 |
| `OLED_PCB`, `OLED_HOLES` | Scheda OLED e interasse dei fori | 27,3 × 27,8 · 23,5 × 23,8 |
| `OLED_AA_DZ`, `OLED_PCB_DZ` | Posizione dei pixel e della scheda rispetto al vetro | +2,5 · −0,6 |
| `SV_*`, `SV_DOME`, `SV_FACE_Y` | **Servo con squadretta montata**: altezza totale dalla base (31 mm nel datasheet), cupola, spessore del braccio | 22,8 × 12,2 × 22,7 · cupola 4,4 · braccio 1,4 |
| `ST_*`, `SHAFT_FLAT_Z` | Stepper: lunghezza dell'albero e dei piatti | albero 10, piatti 6 |
| `ULN_HOLES`, `DHT` | Fori del driver, DHT22 | 29,5 × 26,5 · 25,1 × 15,1 × 7,7 |

Prima del corpo vanno stampati i provini (vedi [Provini](#provini-prima-del-corpo)) per tarare i giochi sulla vostra stampante.
