# «Trova l’errore in 20 minuti»: protocollo di prova con 5 persone

Dicembre 2026 · pagina: `/it/impara/trova-l-errore/` (anche ES ed EN)

## Che cosa vogliamo sapere

Una persona senza esperienza, dopo circa 20 minuti sulla pagina, trova nelle risposte dell’IA più errori di quanti ne trovava all’inizio, senza segnare per sbaglio più parti corrette?

Con 5 persone non si dimostra che la lezione funziona. Si vede se il percorso si capisce, quanto dura davvero e se i numeri vanno nella direzione attesa. Si vedono anche i casi scritti male. **Il risultato si riporta così com’è, senza dichiarare che la lezione funziona.**

## Chi coinvolgere

- 5 adulti che usano poco o per niente strumenti di IA. Non devono lavorare nel giornalismo, nel fact-checking o nella didattica di questi temi.
- Età e abitudini diverse; almeno 2 persone provano dal telefono e almeno 2 dal computer.
- Al massimo 2 persone vicine all’autore (familiari, amici stretti): tendono a impegnarsi di più e a essere più gentili nei commenti.

## Privacy

- Nessun nome sul foglio: solo un codice da P1 a P5, la fascia d’età e il dispositivo.
- Niente registrazioni audio o video. Niente foto dello schermo con dati personali.
- La pagina non invia dati e cancella tutto quando si chiude la scheda: il facilitatore ricopia i numeri a mano dalla schermata del risultato.
- La persona può fermarsi quando vuole, senza dare spiegazioni.

## Materiale

- Il dispositivo della persona o uno messo a disposizione, con una **scheda del browser nuova** (finestra privata va bene).
- Un cronometro.
- Il foglio di raccolta qui sotto, uno per persona.

## Procedura (circa 30 minuti a persona)

1. **Introduzione, 2 minuti.** Leggere questo testo, senza aggiungere spiegazioni sul metodo:
   > «Ti chiedo di provare una pagina che insegna a controllare le risposte dell’intelligenza artificiale. Non stiamo valutando te, stiamo valutando la pagina: se qualcosa non è chiaro è un difetto della pagina. Io guardo e prendo appunti, ma non posso aiutarti. Puoi fermarti quando vuoi.»
2. **Avvio.** Aprire la pagina e far toccare «Inizia il test iniziale». Far partire il cronometro.
3. **Durante la prova il facilitatore non aiuta.** Se la persona chiede, risponde: «Fai come ti sembra giusto». Annota:
   - il tempo alla fine del test iniziale, della pratica e del test finale;
   - i punti in cui la persona esita a lungo, torna indietro o chiede qualcosa.
4. **Risultato.** Sulla schermata finale ricopiare sul foglio:
   - gli errori trovati prima e dopo (su 5);
   - le parti corrette segnate per sbaglio, prima e dopo;
   - **quale serie è uscita per prima.** Aprire «Rivedi le correzioni»: se il primo caso del test iniziale è «Avviso della biblioteca» l’ordine è A→B; se è «Avviso della piscina» è B→A.
5. **Prova extra (facoltativa).** Se la persona vuole farla, ricopiare la riga «Prova extra».
6. **Tre domande finali**, annotando le risposte con parole sue:
   1. «Che cosa controlleresti adesso, in una risposta dell’IA, che prima non controllavi?»
   2. «C’è stato un punto che non era chiaro o ti ha fatto perdere tempo?»
   3. «Lo consiglieresti a qualcuno? Perché?»
7. **Chiusura.** Chiudere la scheda del browser: le risposte si cancellano.

## Foglio di raccolta

| Campo | P1 | P2 | P3 | P4 | P5 |
|---|---|---|---|---|---|
| Fascia d’età | | | | | |
| Dispositivo (telefono / computer) | | | | | |
| Lingua della pagina | | | | | |
| Ordine delle serie (A→B / B→A) | | | | | |
| Errori trovati prima (su 5) | | | | | |
| Parti corrette segnate prima | | | | | |
| Errori trovati dopo (su 5) | | | | | |
| Parti corrette segnate dopo | | | | | |
| Minuti: test iniziale | | | | | |
| Minuti: pratica | | | | | |
| Minuti: test finale | | | | | |
| Minuti totali | | | | | |
| Prova extra (trovati su 2 / parti corrette segnate) | | | | | |
| Errori sfuggiti nel test finale (tipo) | | | | | |
| Punti di esitazione osservati | | | | | |
| Risposte alle 3 domande | | | | | |

## Come leggere i risultati

Decidere **prima** della prova come si leggono i numeri, e non cambiare regole dopo.

- **Riportare i numeri grezzi** di ogni persona, non solo una media. Con 5 persone niente percentuali di successo né test statistici.
- **Miglioramento:** una persona migliora se nel test finale trova più errori **senza** segnare più parti corrette. Se trova più errori ma segna anche più parti corrette, va riportato come «più segnalazioni, non più precisione».
- **Effetto tetto:** chi trova 5 su 5 già all’inizio non può migliorare. Va riportato a parte e non conta né come successo né come insuccesso.
- **Ordine delle serie:** confrontare chi ha fatto A→B con chi ha fatto B→A. Se una serie dà sempre punteggi più alti, le serie non sono equivalenti e i casi vanno ritoccati prima di altre prove.
- **Tempo:** se più di una persona supera i 30 minuti, il percorso va accorciato.
- **Casi difettosi:** se un errore sfugge a 4 o 5 persone su 5, rileggere il caso prima di concludere che è un problema di abilità: può essere ambiguo o scritto male.

## Limiti da dichiarare sempre insieme ai risultati

- 5 persone, scelte per comodità: non rappresentano tutti i principianti.
- Il test finale arriva subito dopo la pratica: non dice quanto resta dopo una settimana.
- I casi sono brevi, inventati e già divisi in parti: nella vita reale trovare un errore è più difficile. La prova extra serve a dare un primo segnale su questo, ma non entra nel confronto.
- La presenza del facilitatore può far impegnare di più le persone.
- L’equivalenza delle serie A e B è stata progettata (stessi tipi di errore, stessa lunghezza) ma non ancora misurata.

## Dopo la prova

Scrivere una nota breve in `docs/` con: data, foglio compilato senza nomi, numeri per persona, citazioni dalle risposte finali e le modifiche decise. Le modifiche ai casi vanno fatte nei file `editorial/learning/spot-the-error/{it,es,en}.json`, mantenendo parallele le serie A e B: il test automatico lo controlla.
