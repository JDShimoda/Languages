# Languages – revisione voce R2, 2 gennaio 2027
- Base GitHub centrale 14c8be9e784f2a1661e62ede95fe2b244bb92072. Le 11 opere e i progressi sono preservati.
- Audit di 550/550 MP3 narrativi e 7.428 battute; 182 gruppi corso/personaggio. Inversione Supertonic identificata nei preset (0–4 femminili, 5–9 maschili), confermata con 10 prove e F0.
- 150 MP3 narrativi rigenerati, 970 battute sostituite (452 Greco B1+, 400 Spagnolo A2, 118 Russo B1), 382 battute maschili/femminili corrette del Russo B1 conservate come campioni audio originali. 150/150 moduli e 1.352 battute verificate, 0 flag durata, metadati cast e cue conformi. M51 sincronizzato. I material didattici non narrativi dei tre corsi non sono cambiati.
- Portoghese BR: da 289 a 843 segmenti della storia, media 14,3 parole (prima 41,8), 12–22 per modulo; 554 confini verificati tramite riconoscimento del testo e pausa misurata; audio e racconto originali invariati, copertura allineamento ASR media 92%. I confini non certi rimangono uniti. Etichetta BR / São Paulo nel catalogo.
- 11 corsi / 603 pagine, zero link mancanti nella build locale. 16 test browser Chromium (4 risoluzioni per 4 corsi), avvio effettivo audio da sessione fredda e riaperta con dati progressi mantenuti. Media R2 a indirizzi revisionati, asset precedenti conservati per rollback.
- Blocco automatico della build se il cast corretto viene alterato; controllo di byte e digest dei nuovi media online necessario prima dell'attivazione.
- Da completare: arabo A1 voce unica; greco A2/B1 voce unica da M21 e Lico precedente; differenziazione voci individuali in altri vecchi corsi. Nessuna certificazione madrelingua né Safari fisico. Controllo ASR del testo campionario è diagnostico, non certificazione linguistica.
- Sorgenti e test archiviati; attivazione live da verificare.

## Esito pubblicazione R2 — 12:18 CET
- GitHub Actions 53289549191: repair e deploy completati con successo. Commit contenuti e44ce7926c1d2a2e8e750b755baeb56cc324b856.
- Verifica indipendente live: tutti i 150 MP3 nuovi corrispondono per SHA-256 e dimensione ai manifest; 202/202 pagine HTML pubbliche identiche byte per byte alla build collaudata.
- Browser cloud: avvio dei player dei quattro corsi modificati, avanzamento verificato per greco e portoghese. Test locale Chromium a 4 larghezze per ciascuno dei quattro corsi superato. Nessuna prova fisica Safari/iPad.
- Sorgenti e test: release https://github.com/JDShimoda/Languages/releases/tag/voice-r2-20270102 e archivio completo Languages_Voci_R2_Consegna.zip in Libreria. Seguito: cast greco/Arabo A1 e identità individuale dei corsi precedenti ancora da completare.
