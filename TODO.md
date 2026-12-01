# InESPugnabile — Cose da fare e informazioni

Progetto d'esame del corso **Internet of Things**: cassaforte IoT stampabile in 3D.

## Scadenze

| Data | Cosa |
|---|---|
| **ven 29 gennaio 2027** | Ultima data disponibile per la consegna del progetto |
| **ven 5 febbraio 2027** | Questionario scritto |
| **lun 8 – gio 11 febbraio 2027** | Discussione orale |

## Piano

Le fasi di lavoro (firmware, dashboard Node-RED, bot Telegram opzionale, stampa, presentazione) con le date
sono in [`PIANO.md`](PIANO.md). Lo stato del firmware passo per passo è in
[`software/firmware/REVISIONE.md`](software/firmware/REVISIONE.md).

## Da fare

- [ ] Decidere il system design (architettura, schema a blocchi, comunicazione)
- [ ] Decidere il logo
- [ ] Decidere attuatori e sensori
- [ ] Decidere se integrare oppure no un bot AI
- [x] Decidere come strutturare la dashboard: Mosquitto + Node-RED Dashboard via MQTT (`PIANO.md`, Fase 2)
- [x] Soglie dinamiche (richiesta della prof): modificabili via MQTT e auto-tarate (`PIANO.md`, Fase 1)
- [ ] Creare il modello 3D definitivo del progetto

## A progetto finito

- [ ] Creare il PowerPoint di presentazione
- [ ] Realizzare un video
- [ ] Scrivere la guida utente

## Informazioni generali

- Repository: [TreBisc/G25-InESPugnabile](https://github.com/TreBisc/G25-InESPugnabile) (privata)
- Teoria, slide e laboratori del corso: cartella superiore `Internet Of Things/`, fuori dal repository
- Modello 3D: `stampa/`, versione Monolite v1 (`stampa/README.md`); la prima bozza è nella cronologia git, commit `702a7d1`
- Identità del brand: `brand/` (leggere prima `brand/BRAND.md`)
- Codice: `software/`
