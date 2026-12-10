# La velocità del dato

**MANZO AI · Il sistema nervoso dell'impresa · Unità 2/4 · Advanced Professional**

Edizione didattica 1.0 · 10 dicembre 2026 · 300 minuti: 120 letture, 140 laboratorio, 40 valutazione. Prerequisito: Unità 1 o competenze equivalenti di mappatura dei processi e responsabilità del dato. Nessuna programmazione obbligatoria. I diagrammi, le soglie e il caso del distributore sono modelli didattici, non prescrizioni universali.

## Il mandato professionale

L'impresa deve sapere non soltanto che cosa è successo, ma quando può saperlo e quali decisioni sono ancora valide. Alla fine di questa unità dovrai distinguere scambio sincrono e asincrono, leggere un contratto di interfaccia, progettare la consegna di eventi con controlli sui duplicati, misurare la freschezza end-to-end, simulare un incidente e motivare una scelta architetturale. Il dossier dell'Unità 1 costituisce la baseline: ordini, spedizioni e fatture hanno fonti autorevoli distinte. L'integrazione non modifica arbitrariamente queste responsabilità.

## Lettura 1 · Il tempo cambia il significato del dato

*20 minuti · Freshness, latenza e consistenza*

Alle 10:00 il responsabile commerciale vede quattro casse disponibili. Alle 10:01 le promette al cliente. Il magazzino le aveva già impegnate alle 09:58, ma il programma commerciale riceve gli aggiornamenti soltanto ogni ora. Nessuno ha alterato i numeri: la decisione è stata presa usando una rappresentazione del passato. Il problema della prima unità, che riguardava l'autorità del dato, ora assume una dimensione temporale.

**Dal quotidiano al tecnico.** Distingui event time (quando avviene il fatto), processing time (quando il sistema lo tratta), ingestion time (quando entra nel sistema ricevente) e observation time (quando viene consultato). Una misura di latenza di propagazione è la differenza tra il momento in cui il dato diventa disponibile al destinatario e il momento dell'evento. L'età dell'informazione consultata è invece il tempo trascorso dall'evento o dalla versione rilevante al momento della lettura. I due indicatori non coincidono: una replica aggiornata subito può non ricevere altri eventi per ore. Per distinguere l'assenza legittima di eventi da un'integrazione interrotta possono servire heartbeat, watermark o controlli periodici sullo stato della sorgente.

L'espressione «tempo reale» è troppo vaga per un capitolato. Una conferma di prenotazione delle scorte potrebbe richiedere un controllo sincrono prima di promettere il prodotto; un report mensile potrebbe tollerare un aggiornamento giornaliero. Si definisce quindi una finestra di freschezza per specifica decisione, tenendo conto delle conseguenze del dato obsoleto. La consistenza eventuale permette a copie e proiezioni di convergere in assenza di nuove modifiche, sotto le ipotesi del sistema; non garantisce da sola un ritardo massimo. Non usare il valore di una replica per autorizzare un'operazione critica quando la sua attualità non è dimostrata.

**Ritorno all'impresa.** Il distributore dell'Unità 1 conserva le 40 casse ordinate e le 36 consegnate come eventi distinti. Se il magazzino pubblica la spedizione dopo due minuti e l'amministrazione la acquisisce dopo altri tre, l'aggiornamento arriva dopo cinque minuti. Se la fattura può essere emessa nel frattempo, una buona regola non è «aggiornare più spesso», ma vietare l'emissione finché manca una spedizione confermata e riconciliata. Questa è una precondizione di business, non un miglioramento cosmetico della velocità.

**Verifica ragionata.** Un sistema risponde in 50 millisecondi con giacenze vecchie di due ore. È veloce ma non necessariamente adeguato alla decisione. Indica quale timestamp serve, quale soglia è accettabile e cosa accade oltre soglia.

## Lettura 2 · Le API come contratti tra responsabilità

*20 minuti · HTTP, contratto, autorizzazioni*

Quando il commerciale telefona al magazzino per chiedere la disponibilità, non sta soltanto comunicando: sta chiedendo a una funzione organizzativa autorizzata di esporre un'informazione. Un'API trasferisce questa relazione nel software. Non è un tubo senza regole; è un'interfaccia con un insieme di operazioni e condizioni dichiarate.

**Formalizzazione.** Una API HTTP può definire un'operazione di lettura `GET /orders/O-001`, un'operazione di creazione, parametri, schema di risposta, errori e requisiti di autenticazione. OpenAPI è una specifica per descrivere tali interfacce [S1]; il documento non garantisce che l'implementazione le rispetti. Il contratto deve descrivere anche unità, significato, identificativi, obbligatorietà, versionamento, effetti delle operazioni e casi di errore. Un `200` HTTP non prova che il dato sia semanticamente corretto. Un timeout non prova che la scrittura non sia avvenuta.

| Campo del contratto | Esempio progettuale |
|---|---|
| Identificatore | orderId: O-001, stabile tra sistemi |
| Quantità | shippedCases, intero non negativo, unità casse |
| Versione | shipmentVersion, progressiva nel dominio spedizione |
| Evento e aggiornamento | timestamp UTC e semantica dichiarata |
| Accesso | solo operatore autorizzato per quello specifico ordine |
| Errore | stato non valido, record assente, accesso negato, servizio indisponibile |

**Dal tecnico al quotidiano.** Autenticare equivale a identificare chi entra in magazzino; autorizzare equivale a stabilire a quali scaffali può accedere e quali operazioni può compiere. Il ruolo non basta: anche un commerciale autorizzato a vedere ordini deve essere limitato agli ordini pertinenti al suo perimetro. OWASP descrive rischi di autorizzazione a livello di oggetto [S2]. La verifica deve avvenire nel servizio che controlla il dato, non soltanto nascondendo pulsanti. Proteggi credenziali lato server, minimizza i campi restituiti e definisci tempi di conservazione dei log.

HTTP distingue la semantica dei metodi idempotenti: l'effetto intenzionale sul server delle ripetizioni identiche resta quello di una singola richiesta [S3]. Una creazione via POST non è automaticamente idempotente; un'identità di operazione può renderla sicura da ripetere se il servizio ne impone l'unicità e controlla che il payload sia coerente. Non assumere che un header inventato dal client garantisca questa proprietà. Il contratto deve dichiarare cosa succede quando la stessa chiave viene riutilizzata con contenuto diverso.

**Applicazione.** Redigi un contratto per il recupero della spedizione di O-001. Definisci tre risposte di errore e verifica che la quantità non sia interpretata come pezzi. Progetta una prova negativa: un utente autenticato senza diritto di vedere O-002 non riceve i suoi dati.

## Lettura 3 · Quando l'impresa comunica per eventi

*20 minuti · Sistemi sincroni, asincroni e scelta del pattern*

Una telefonata chiede una risposta immediata; una notifica comunica che qualcosa è accaduto. Se il magazzino deve confermare prima di riservare le scorte, serve una risposta operativa coerente con la prenotazione. Se deve informare amministrazione e analisi che una spedizione è partita, non è necessario che i due reparti siano disponibili nello stesso istante. L'architettura riflette questa distinzione.

**Formalizzazione tecnica.** Una richiesta sincrona lega il chiamante alla disponibilità e ai tempi del ricevente. Un evento descrive un fatto avvenuto; un comando richiede un'azione che può riuscire o fallire. Una coda trasferisce lavoro ai consumatori; un broker può distribuire eventi a più sottoscrittori. Un webhook è una notifica inviata a un endpoint, non una garanzia di consegna o autenticità. I pattern non sono intercambiabili senza studiare i vincoli. CloudEvents specifica un formato comune per descrivere eventi e identifica un evento mediante la coppia fonte e ID [S4]. Non impone una semantica di consegna né sostituisce il contratto di dominio.

La decisione architetturale dovrebbe partire dalle precondizioni del processo. Per promettere quantità usa una riserva atomica sul sistema responsabile; un GET seguito da una scrittura separata può subire una corsa concorrente. Per comunicare la spedizione confermata usa un evento con `source`, `id`, tipo, identificativo ordine, versione e quantità. Evita di pubblicare dati personali non necessari. La fattura può essere preparata in asincrono ma la sua emissione richiede comunque controlli coerenti con il processo.

| Scelta | Punto di forza | Limite da governare |
|---|---|---|
| Batch periodico | semplicità e costo prevedibile | intervallo di obsolescenza e riconciliazione |
| API sincrona | risposta necessaria alla decisione | dipendenza dalla disponibilità, timeout |
| Eventi asincroni | disaccoppiamento temporale | duplicati, ordine, ritardi e recupero |

**Ritorno all'impresa.** Il direttore richiede un aggiornamento immediato per tutto. Controproposta: riserva sincrona per l'impegno delle scorte, evento asincrono per spedizione e report, aggiornamento giornaliero per l'analisi storica non critica. Motiva il costo di ogni scelta, documenta il rischio residuo e individua un'alternativa se il servizio non è disponibile. Non promettere sincronizzazione perfetta.

**Verifica ragionata.** Una mail automatica dice che la spedizione è partita, ma il programma è indisponibile. La mail non è la fonte autorevole. Verifica l'evento registrato, conserva la notifica separata e stabilisci una procedura di recupero.

## Lettura 4 · La seconda volta non deve produrre una seconda fattura

*20 minuti · Idempotenza, retry, outbox e riconciliazione*

Il sistema del magazzino invia «36 casse spedite». L'amministrazione registra la notifica ma il messaggio di conferma si perde. Il magazzino ritenta. Se l'amministrazione interpreta il nuovo arrivo come una seconda spedizione, il processo può generare una fattura duplicata. Il retry, che doveva rendere affidabile il servizio, ha amplificato il problema.

**Dal linguaggio quotidiano al tecnico.** In un'integrazione con consegna almeno una volta un messaggio può arrivare più volte. Per neutralizzare il duplicato, il consumatore conserva una chiave univoca dell'evento, verifica l'identità del contenuto e registra elaborazione ed effetto applicativo in modo atomico quando possibile. La chiave tecnica di un evento non basta a impedire due fatture dello stesso ordine se eventi diversi chiedono la medesima azione: serve anche un vincolo di unicità della specifica operazione di business (ad esempio per spedizione e tipo di documento). Non affermare che il broker garantisca «exactly once» per tutti gli effetti esterni. Definisci cosa conta come effetto e il confine transazionale.

Un secondo rischio: il magazzino salva una spedizione nel database ma si interrompe prima di pubblicare l'evento. Il transactional outbox inserisce dato ed evento da pubblicare nella stessa transazione locale; un processo separato inoltra gli eventi confermati. L'inoltro può ancora duplicarli, quindi il consumatore deve essere preparato [S5]. Non è una transazione globale e non elimina la necessità di riconciliazione. Se un messaggio arriva fuori ordine, usa una versione specifica del dominio: un evento vecchio non deve sovrascrivere una proiezione più recente. Una lacuna di versione può richiedere replay o recupero dalla sorgente, non aggiornamento cieco.

| Incidente | Controllo progettuale | Evidenza attesa |
|---|---|---|
| Timeout | retry limitato con backoff e jitter; verifica esito | stesso ID di operazione, nessun effetto doppio |
| Duplicato | deduplicazione e vincolo di business | registro di scarto, totale invariato |
| Fuori ordine | versione e verifica della lacuna | proiezione non regressiva |
| Evento perso o non pubblicato | outbox, allarme, riconciliazione | differenza rilevata e recuperata |
| Errore permanente | quarantena o dead-letter queue, intervento | responsabile, causa e ripristino tracciati |

**Ritorno all'impresa.** Sulla spedizione S-001 il consumatore riceve E-1 due volte; l'importo previsto resta 36 × 18 = 648 euro. Una seconda versione conferma 38 casse: il sistema può aggiornare una proiezione autorizzata, ma se la fattura è stata emessa serve una rettifica governata, non la riscrittura silenziosa della storia. Il laboratorio usa una proiezione pre-fattura, non un sistema fiscale reale.

**Verifica ragionata.** Prima di effettuare replay di un evento in produzione, stabilisci se l'effetto esiste già e se un replay può inviare comunicazioni o movimentare denaro. Definisci un ambiente di prova e una procedura di approvazione.

## Lettura 5 · Misurare il servizio, non soltanto il server

*20 minuti · SLI, SLO e osservabilità*

Il server risponde, la dashboard è verde e il cliente attende ancora la conferma. La salute dell'infrastruttura non coincide con quella del processo. Un report che mostra solo CPU e memoria non rivela se l'ordine è arrivato in amministrazione. Il manager deve definire un indicatore comprensibile dal reparto responsabile del risultato.

**Formalizzazione.** Uno SLI (service level indicator) è una misura del servizio; uno SLO (service level objective) fissa l'obiettivo, la popolazione e la finestra di osservazione. Un SLA è invece un accordo con condizioni e possibili conseguenze contrattuali; non è sinonimo di SLO. Esempio didattico: almeno 99% delle spedizioni confermate diventa disponibile al destinatario entro 120 secondi nel mese, incluse quelle non ricevute entro la scadenza come insuccessi. Non misurare soltanto gli eventi arrivati: si introduce un bias di sopravvivenza. I dati tardivi vanno contabilizzati secondo una politica esplicita [S6].

Su 200 eventi, 194 entro soglia producono 97%: non soddisfano l'obiettivo 99%, che consentirebbe al massimo due insuccessi. L'error budget è esaurito e superato di quattro eventi. Un percentile sintetizza una distribuzione: p95, secondo la convenzione nearest rank, è il valore in posizione arrotondata per eccesso di 0,95 × n della serie ordinata. Con soli cinque campioni coincide con il massimo; non è una stima robusta della coda di una distribuzione produttiva. Non scambiare percentili di latenza calcolati sui soli successi con l'indicatore di completezza.

OpenTelemetry descrive strumenti e convenzioni per raccogliere tracce, metriche e log [S7]. Un log registra un fatto osservato, una metrica aggrega misure, una traccia collega operazioni che contribuiscono a una richiesta. In un processo distribuito conserva correlation ID e riferimenti all'evento; evita di registrare intere fatture o token di accesso per comodità. Controlla clock, campionamento, accesso ai log e scadenza di conservazione. Il monitoraggio serve a decidere: chi riceve l'allarme? Entro quanto deve indagarlo? Chi può sospendere il flusso?

**Applicazione.** Costruisci un SLI su 10 spedizioni con latenza nota e due non ricevute entro soglia. Se 9 delle 10 sono puntuali, il risultato è 9/12 = 75%, non 90%. Documenta l'origine del denominatore e la finestra. Per la sola latenza dei ricevuti indica esplicitamente la popolazione. La qualità del servizio richiede entrambe le letture.

## Lettura 6 · Progettare la continuità del flusso

*20 minuti · Architettura, sicurezza e migrazione*

Il giorno del picco natalizio non è il momento in cui scoprire che due sistemi interpretano diversamente i resi. Il progetto di integrazione deve prevedere la transizione e il ritorno a una condizione operabile. Una migrazione non è riuscita soltanto perché i dati hanno attraversato l'API.

**Formalizzazione tecnica.** Un Architecture Decision Record (ADR) conserva contesto, decisione, alternative, vincoli e conseguenze. Il contratto dati richiede test di schema, regole semantiche, versionamento compatibile o piano di migrazione per cambi incompatibili. Per ridurre il rischio, usa dati sintetici, test di integrazione, esecuzione parallela senza effetti duplicati, riconciliazione indipendente e criteri di stop. Un canary espone una quota limitata del traffico, se l'architettura lo consente; il rollback della release non annulla automaticamente scritture, pagamenti o documenti già emessi. Le compensazioni devono seguire regole di business autorizzate.

La sicurezza ha un ruolo progettuale: autenticazione fra servizi, autorizzazioni granulari, cifratura in transito, gestione delle credenziali, validazione dell'input e gestione delle dipendenze. Un sistema che accetta eventi da qualsiasi mittente non è affidabile soltanto perché l'ID è univoco. I controlli devono essere verificati sul confine che esegue l'operazione [S2]. Stabilire RTO (tempo obiettivo di ripristino) e RPO (perdita di dati tollerata espressa in tempo) per ciascun servizio è una decisione da condividere con il business; non sono automaticamente garantiti da un backup.

**Decisione professionale.** Per il distributore seleziona un solo processo pilota: acquisizione delle spedizioni senza emissione automatica di fatture. Definisci una soglia di puntualità, controlli per duplicati e versioni, confronto giornaliero con il WMS e una procedura manuale di emergenza. La promozione a produzione richiede riscontri, approvazione e responsabilità esplicite. Un agente IA non dovrà tentare di correggere da solo una discrepanza tecnica: l'Unità 3 inizierà da questo confine.

**Verifica ragionata.** Se il pilota rispetta la velocità ma genera due effetti per un evento, l'esito è NO-GO. La sicurezza e la correttezza non si compensano con un indicatore di prestazione elevato.

## Laboratorio · Integration Control Room

140 minuti. Tutti i dati sono simulati. Riprendi l'ordine O-001 e la spedizione S-001 del dossier precedente. Parti da una proiezione di 36 casse a 18 euro (648 euro), senza fattura emessa. Il simulatore riproduce un consumatore con stato locale, non una coda reale.

| Fase | Minuti | Consegna |
|---|---:|---|
| 1. Contratto | 25 | schema, semantica, identità, errori e autorizzazioni |
| 2. Scelta dei flussi | 25 | matrice batch/API/eventi e ADR |
| 3. Incidenti | 40 | sequenza normale, duplicato, conflitto, evento tardivo, lacuna e recupero |
| 4. Misurazione | 30 | SLI e SLO, conteggi, denominatore, azione |
| 5. Rilascio | 20 | stop, recovery, responsabile e decisione |

Il laboratorio interattivo applica versioni progressivamente numerate alla stessa spedizione. Eventi duplicati non mutano lo stato; un ID riutilizzato con contenuto diverso viene rifiutato; un evento precedente è ignorato; una lacuna è sospesa fino al recupero. Il recupero esplicito dalla sorgente simulata non deve essere confuso con un replay indiscriminato. Ripeti almeno due sequenze e registra esiti, stato e importo. Il modulo SLI calcola esclusivamente la quota osservata di eventi entro soglia, non una promessa di disponibilità. Proponi anche come dimostrare la completezza del denominatore in un'impresa reale.

## Valutazione professionale

40 minuti: 15 quiz, 10 cruciverba, 15 discussione del dossier. Rubrica proposta su 100 punti: contratto semantico 20; scelta architetturale 20; gestione incidenti e riconciliazione 25; misurazione e osservabilità 20; decisione e piano di rilascio 15. Per ogni criterio assegna 0% (assente), 50% (parziale), 75% (motivato), 100% (completo con prove) del peso. Soglia formativa 75/100, almeno 8/10 al quiz e nessun blocco critico irrisolto (effetti duplicati, accesso improprio, riconciliazione impossibile). Non è certificazione.

## Glossario

API: interfaccia programmabile. Batch: elaborazione periodica in gruppo. Event time: tempo del fatto. Freshness: attualità dell'informazione rispetto all'uso. Idempotenza: proprietà di una ripetizione che non moltiplica l'effetto intenzionale. Outbox: registro transazionale degli eventi da inoltrare. Retry: nuovo tentativo controllato. SLI: indicatore misurato. SLO: obiettivo del servizio. Trace: percorso correlato delle operazioni. Replay: rielaborazione controllata di eventi. ADR: registro delle decisioni architetturali. RTO/RPO: obiettivi di ripristino e perdita temporale tollerata.

## Fonti e limiti

- [S1] [OpenAPI Specification](https://spec.openapis.org/oas/latest.html), fonte primaria della specifica, versione variabile: fissare la versione usata nel contratto.
- [S2] [OWASP API1:2023 Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/), guida di comunità, non norma.
- [S3] [RFC 9110, HTTP Semantics, §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2), standard tecnico.
- [S4] [CloudEvents specification](https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md), fonte del progetto; main è evolutivo, fissare una release stabile in produzione.
- [S5] [AWS Prescriptive Guidance, Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html), guida tecnica di un fornitore; non prova un vantaggio economico universale.
- [S6] [Google Cloud SLO API](https://developers.google.com/resources/api-libraries/documentation/monitoring/v3/python/latest/monitoring_v3.services.serviceLevelObjectives.html), documentazione tecnica; obiettivi e calcoli del corso sono ipotesi didattiche.
- [S7] [OpenTelemetry — observability primer](https://opentelemetry.io/docs/concepts/observability-primer/), documentazione del progetto.

Riferimenti individuati tramite ricerca web del 9 dicembre 2026; revisione puntuale completa, accessibilità e versione finale delle fonti da chiudere in una successiva revisione specialistica. Non ci sono dati misurati di aziende reali in questo laboratorio. Il docente può usare il caso NASA dell'Unità 1 per discutere compatibilità semantica, senza trasformarlo in evidenza causale a favore di un pattern software specifico.
