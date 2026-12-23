# Languages · Biblioteca personale
Catalogo permanente GitHub Pages. I corsi restano autonomi e leggibili anche da smartphone. Nessun server, database, chiave API o abbonamento supplementare.

## Una sola configurazione
1. Crea/riusa un repository GitHub pubblico chiamato Languages. Non cancellare un progetto se vuoi mantenere URL e storia. Fai un backup prima di eliminare vecchi file. Se riparti da un repository vuoto, scegli main come ramo.
2. Con GitHub Desktop clona il repository sul PC. Estrai questo ZIP, apri la cartella e copia **tutto il contenuto**, inclusa .github, nella cartella del repository (non creare una cartella Languages dentro Languages).
3. In GitHub Desktop: Commit to main, Push origin.
4. Su GitHub: Settings > Pages > Build and deployment > Source > GitHub Actions. Seleziona GitHub Actions (non Deploy from a branch). Nella scheda Actions apri “Languages - pubblica biblioteca”, clicca Run workflow, main, Run workflow. Attendi che build e deploy diventino verdi. Settings > Pages mostra il link Visit site.
5. Da ora in poi: aggiungi soltanto le cartelle dei corsi, fai Commit e Push. Il catalogo viene rigenerato e il sito ripubblicato. L'indice pubblicato si genera nel workflow; non modificarlo manualmente.

## Come dev'essere ogni nuovo corso
Uno ZIP contiene ad esempio:
    greek/
      a2-akropolis/
        index.html
        course.json
        pdf/
        audio/
        assets/
Le risorse del player devono essere relative alla cartella di quel corso e realmente presenti. Per una nuova lingua usa una cartella di primo livello con nome in inglese. Aggiungi la cartella all'archivio conservando il percorso: non sovrascrivere l'index.html di radice. Una seconda lezione/edizione dello stesso corso deve aggiornare il suo stesso percorso. Un nuovo corso ha il proprio percorso. course.json è facoltativo e contiene title, level, modules (numero), description. Se manca, il catalogo usa il titolo HTML. Corsi senza index.html non compaiono. Il campo hidden:true esclude il corso. Il sistema non modifica o cancella gli altri corsi.

## Attenzione
GitHub Pages standard pubblica il contenuto in rete. Non caricare credenziali, segreti, materiale con diritti di diffusione non verificati, dati personali o sorgenti riservati. Il generatore esclude dalla pubblicazione cartelle sorgenti e script, ma un repository pubblico rende comunque accessibili i file che vi committi. Conservare zip e sorgenti originali privatamente. Il catalogo non sincronizza i progressi personali da un dispositivo all'altro: dipende dal singolo player. Il catalogo e i corsi non consumano chiamate API durante la navigazione.
