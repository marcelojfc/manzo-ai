# Dai silos al cervello centrale

**Il sistema nervoso dell'impresa · Unità 1/4 · Advanced Professional · MANZO AI Knowledge & Prompt Lab**

Edizione didattica 1.0 — 10 dicembre 2026. Durata progettata: 300 minuti (120 letture, 140 laboratorio, 40 valutazione). Prerequisito: familiarità con almeno un processo aziendale. Non occorre programmare.

## Il mandato professionale

Non si tratta di scegliere un gestionale. Si tratta di stabilire quali fatti l'impresa può conoscere, da quali evidenze, con quale tempestività e sotto la responsabilità di chi. Al termine saprai modellare un processo AS-IS, scegliere fonti autorevoli per dominio, definire controlli semantici e di riconciliazione, progettare un'architettura TO-BE, valutare un caso d'uso IA e motivare una decisione go/no-go. Il dossier conclusivo è un progetto preliminare, non una certificazione di conformità.

Il caso ricorrente è una simulazione: un distributore per la ristorazione, 25 dipendenti, quattro reparti e strumenti non sincronizzati. Un ristorante ordina 40 casse; ne riceve 36; la fattura riporta 40 al prezzo di listino anziché quello pattuito. I valori monetari aggiunti nelle attività sono inventati per l'esercizio. I casi storici hanno fonti separate.

## Lettura 1 · Quando l'impresa non conosce sé stessa

*20 minuti · Diagnosi della frammentazione*

Lunedì mattina il commerciale mostra quaranta casse vendute. La logistica mostra trentasei casse consegnate. L'amministrazione mostra quaranta casse fatturate. Tutte le schermate possono essere formalmente corrette: rappresentano eventi diversi. L'errore nasce quando l'impresa confonde quegli eventi e decide che sono equivalenti. Se il responsabile pretende un solo numero senza chiarire quale domanda sta ponendo, anche il sistema più sofisticato produrrà una risposta ambigua.

Un silo informativo è un insieme di informazioni difficilmente accessibili o riutilizzabili fuori dal proprio perimetro organizzativo. La separazione può essere tecnologica, semantica, procedurale o intenzionale (per ragioni legittime di sicurezza). Non ogni separazione è un difetto. L'isolamento diventa disfunzionale quando impedisce un processo autorizzato o genera riconciliazioni incontrollate. La frammentazione non si misura contando le applicazioni: si misura osservando le dipendenze, la ripetizione del lavoro e le conseguenze degli errori.

**Dal linguaggio quotidiano al tecnico.** Un campo chiamato «quantità» può significare quantità ordinata, impegnata, spedita, fatturata o restituita. L'interoperabilità sintattica permette di trasmettere il campo; quella semantica permette di interpretarlo nello stesso modo. Il debito informativo è qui una metafora gestionale: il costo futuro dei compromessi non governati, non una voce contabile standard. Un contratto dati (data contract) esplicita schema, unità, significato, vincoli e responsabilità di modifica. Un file può rispettare il formato e violare il significato.

**Caso documentato — NASA, 1999.** Nel Mars Climate Orbiter i valori dell'impulso scambiati tra operazioni e navigazione usavano libbre-forza-secondo anziché newton-secondi (forza moltiplicata per tempo, non forza divisa per tempo). Il caso mette in luce la necessità di validare la semantica dell'interfaccia, oltre ai controlli di processo. Non dimostra che un singolo controllo avrebbe evitato il fallimento. [S1]

**Caso documentato — Public Health England, 2020.** Il comunicato del 4 ottobre riconosce un problema di caricamento nel flusso di risultati di laboratorio, con 15.841 casi non inclusi tempestivamente. Le ricostruzioni giornalistiche sul limite del file non vanno confuse con il comunicato ufficiale; non attribuiamo un meccanismo preciso senza evidenza primaria. [S2]

**Caso documentato — JPMorgan, 2012.** La SEC descrive carenze dei controlli, incluse errate elaborazioni su fogli di calcolo. Non riduciamo le perdite a Excel né a un singolo errore matematico. [S3] Il professionista deve domandarsi quale controllo indipendente mancava, non semplicemente quale strumento fosse in uso.

**Ritorno all'impresa.** Misura il numero di trascrizioni manuali per ordine, le rettifiche ogni 100 fatture e le ore di riconciliazione per mese. Una baseline ipotetica di 120 ordini mensili, due trascrizioni da 3 minuti ciascuna e 8 rettifiche da 15 minuti produce 12 ore di trascrizione e 2 ore di rettifica: 14 ore mensili, se le attività non si sovrappongono. È una stima del lavoro, non una misura del costo totale; occorre osservare volumi e tempi reali, aggiungere costi di controllo e distinguere attività eliminabili da quelle indispensabili.

**Verifica ragionata.** Due file riportano 40 e 36. Prima di correggerli, individua evento, unità, periodo e fonte. Se rappresentano ordine e spedizione, mantenerli distinti è corretto.

## Lettura 2 · La verità del dato non è un database

*20 minuti · Single Source of Truth e Master Data Management*

Quando il commerciale cambia un prezzo, l'amministrazione non dovrebbe scoprire la novità da un reclamo. Ma non dovrebbe neppure modificare le fatture già emesse solo perché il prezzo corrente è cambiato. Questa apparente contraddizione mostra perché la fonte unica è più sofisticata di un foglio condiviso.

La Single Source of Truth (SSOT) è un principio di autorità informativa, contestuale al dato e al suo uso. Il System of Record (SoR) è il sistema autorevole per registrare uno specifico dominio o evento. Un'organizzazione può avere più SoR coordinati. Un dato anagrafico (master data) descrive un'entità relativamente stabile, come prodotto o cliente; un dato transazionale registra un evento, come conferma ordine o spedizione; un dato di riferimento definisce categorie o codici. Il Master Data Management (MDM) disciplina identificazione, deduplicazione, regole di qualità, condivisione e risoluzione dei conflitti dei master data. Un golden record è una rappresentazione consolidata secondo regole esplicite; non è garanzia automatica di esattezza. Il riferimento DAMA è metodologico [S4].

**Dal tecnico al quotidiano.** Due schede cliente con lo stesso nome potrebbero descrivere due soggetti diversi. Unire automaticamente sulla base del nome può compromettere fatturazione e privacy. Verifica identificativi autorizzati, gestisci i casi ambigui e conserva la provenienza delle fusioni. Un record con dati incompleti non diventa affidabile perché è centrale.

Il prezzo concordato appartiene a un accordo con validità temporale. Se il prezzo passa da 18 a 20 euro, un ordine confermato a 18 può dover conservare quel valore secondo il contratto. Una copia derivata e versionata può essere necessaria per preservare la storia: non è una seconda fonte autorevole indipendente. La validità del dato (quando il fatto vale nel mondo) va distinta dal momento in cui il sistema lo registra. Se la rettifica arriva dopo, occorre sapere quale versione era conosciuta all'epoca.

| Entità o evento | Fonte autorevole proposta | Responsabile | Regola |
|---|---|---|---|
| Cliente | CRM o anagrafica governata | Commerciale | Identificativo univoco; deduplica approvata |
| Accordo prezzo | Registro condizioni | Commerciale | Validità, approvazione e versione |
| Ordine confermato | ERP / gestione ordini | Vendite | Prezzo concordato congelato con riferimento all'accordo |
| Spedizione | WMS / registro spedizioni | Logistica | Quantità effettiva e identificativo ordine |
| Fattura emessa | Gestionale contabile | Amministrazione | Rettifica tramite processo autorizzato; non sovrascrittura arbitraria |

**La responsabilità.** Data Owner: accountable per decisioni sul dominio; Data Steward: cura operativa di qualità e metadati; Data Custodian: presidio tecnico, conservazione e sicurezza. Sono ruoli organizzativi che qui adottiamo come modello, non titoli imposti per legge. Una persona può ricoprire più ruoli in una PMI, ma le autorizzazioni e le responsabilità devono restare comprensibili. Il proprietario non è necessariamente chi inserisce il dato.

**Verifica ragionata.** Un ordine approvato ieri deve usare il listino modificato oggi? Non si può decidere senza conoscere accordo, validità e regole del processo. Progetta una fonte che consenta di ricostruire entrambe le versioni.

## Lettura 3 · Anatomia di un ERP

*20 minuti · Architettura dei sistemi aziendali*

In una piccola azienda un solo gestionale può coprire vendite, acquisti e contabilità. In una più grande, applicazioni specializzate convivono. La scelta non dipende dal fascino del prodotto ma dal modo in cui l'architettura sostiene le attività. La storia aziendale di SAP documenta la ricerca di integrazione e dati tempestivi già nei primi anni Settanta; RF è il sistema contabile originario associato al real time [S5]. È una fonte sulla storia dell'azienda, non una misurazione di efficacia del mercato.

ERP (Enterprise Resource Planning): coordinamento dei processi e delle risorse; CRM (Customer Relationship Management): relazioni e attività commerciali; WMS (Warehouse Management System): operazioni di magazzino; POS (Point of Sale): transazioni di vendita al punto cassa; BI (Business Intelligence): analisi e indicatori. I confini possono sovrapporsi. Un ERP può essere modulare e distribuito; un database fisico unico non è requisito universale. OLTP indica elaborazione transazionale; OLAP indica elaborazione analitica multidimensionale. Un report può leggere una replica senza essere autorizzato a modificare il fatto originario.

**Dal quotidiano al tecnico.** Il commerciale conferma 40 casse; il sistema riserva disponibilità secondo le regole aziendali; il magazzino registra un prelievo; il vettore consegna 36; l'amministrazione determina le righe fatturabili secondo contratto e regole applicabili. Non tutti gli eventi sono simultanei. L'ordine attraversa stati (ricevuto, confermato, parzialmente evaso, chiuso). Non confondere giacenza fisica con disponibilità alla promessa: quest'ultima può dipendere da riserve, impegni e approvvigionamenti.

Una suite integrata riduce certe interfacce, ma può aumentare dipendenza dal fornitore e rigidità organizzativa. Un approccio best-of-breed seleziona strumenti specializzati e richiede più lavoro di integrazione. Davenport evidenzia i compromessi tra standardizzazione e esigenze peculiari dell'impresa [S6]. La scelta va motivata attraverso TCO (total cost of ownership: licenze, migrazione, integrazione, formazione, esercizio, uscita), criticità dei processi e capacità interne. Non promettere risparmi senza baseline.

**Caso documentato — Hershey, 1999.** La relazione societaria depositata presso SEC descrive difficoltà dopo l'introduzione dell'ultima fase del sistema integrato e un ulteriore vincolo relativo agli spazi di carico nei periodi di picco [S7]. Una migrazione non è solo tecnica: richiede dati iniziali verificati, prove end-to-end con volumi rappresentativi, gestione delle eccezioni, piano di transizione e ripristino. Il caso non dimostra l'inadeguatezza universale degli ERP. Evitiamo cifre di perdita non convalidate.

**Decisione professionale.** Se la priorità è prevenire fatture errate, può bastare un'integrazione controllata tra ordini, spedizioni e contabilità. Un progetto ERP completo è un'opzione da confrontare, non una conclusione obbligata. Definisci criteri di successo e rollback prima del go-live.

## Lettura 4 · Seguire il dato lungo il processo

*20 minuti · AS-IS, TO-BE, Data Lineage e controlli*

Il responsabile del magazzino dice che la spedizione è partita; il cliente sostiene che mancano quattro casse. La domanda utile non è chi abbia ragione in astratto: è quale evidenza esista per ogni transizione. Una mappa del processo AS-IS descrive ciò che avviene realmente; la TO-BE descrive ciò che dovrebbe avvenire dopo il cambiamento. La prima va validata con chi svolge il lavoro, altrimenti si disegna un processo immaginario.

Il Data Lineage descrive la provenienza e le trasformazioni del dato dal punto di origine agli utilizzi successivi. La mappa dei processi descrive invece attività, attori e decisioni. Una swimlane separa graficamente le responsabilità per funzione. Un identificativo di correlazione consente di collegare eventi relativi allo stesso ordine anche se attraversano più applicazioni. Un audit trail conserva evidenze degli eventi o delle modifiche, secondo le regole di conservazione e protezione applicabili.

**Un errore che viaggia.** Una richiesta di spedizione viene ritrasmessa dopo un timeout. Se il sistema ricevente interpreta la seconda richiesta come un nuovo ordine, rischia una spedizione doppia. L'idempotenza è la proprietà per cui ripetere una determinata operazione con la stessa chiave non produce ulteriori effetti indesiderati. Non significa che ogni API sia automaticamente idempotente. Il contratto deve stabilire chiave, ambito, durata e gestione dei conflitti; la riconciliazione resta necessaria. L'Unità 2 approfondirà code, retry, eventi e latenza.

**Controlli da progettare.** Preventivi: validazione di identificativo, unità, quantità e autorizzazione. Rilevativi: riconciliazione di ordini, consegne e fatture; segnalazione delle discrepanze. Correttivi: gestione eccezioni, rettifiche con approvazione, riprocessamento controllato. Un controllo efficace ha soglia, responsabile, evidenza e azione se fallisce.

Esempio didattico: ordine 40 casse, consegnate 36, prezzo concordato 18 euro per cassa, listino 20. Assumiamo fatturazione delle sole quantità consegnate e nessuna imposta, sconto o spesa. Fattura errata 40 × 20 = 800 euro; importo atteso 36 × 18 = 648 euro; differenza 152 euro. La discrepanza quantitativa vale 4 × 20 = 80 euro a prezzo fatturato; quella di prezzo vale 36 × 2 = 72 euro sulla quantità consegnata. Totale 152. La scomposizione dipende dall'ordine di calcolo, ma il totale deve riconciliarsi. Non si emette automaticamente una rettifica sulla base della simulazione.

**Verifica ragionata.** Progetta la regola di riconciliazione, identifica fonte e responsabile, descrivi che cosa succede se la consegna è parziale oppure il prezzo è mancante. Il sistema deve distinguere un'eccezione autorizzata da un errore.

## Lettura 5 · Quando i dati diventano utilizzabili dall'IA

*20 minuti · AI Readiness, retrieval e affidabilità*

Un direttore chiede al copilota quali ordini rischiano un ritardo. Il sistema trova un foglio con spedizioni previste, una mail con una modifica e un documento che descrive la procedura. La risposta può sembrare convincente, ma quali fatti erano validi al momento della domanda? Un modello generativo non può risolvere autonomamente una controversia tra fonti senza criteri per farlo.

RAG (Retrieval-Augmented Generation) recupera informazioni contestuali da una fonte e le fornisce al modello per generare una risposta. Non garantisce verità, aggiornamento o autorizzazione: il recupero può omettere il documento corretto, restituire una versione superata o includere contenuti ostili. Per importi contabili e quantità, è spesso preferibile un'interrogazione strutturata autorizzata e un calcolo deterministico rispetto alla generazione libera di numeri. Il modello può spiegare il risultato, citando fonte e data di estrazione.

Le dimensioni della qualità del dato includono accuratezza, completezza, coerenza, tempestività, validità e unicità. Misurale rispetto all'uso: una data di consegna può essere completa ma obsoleta. Non esiste una soglia valida per tutte le aziende. Definisci, ad esempio, l'indicatore di completezza degli ordini come ordini con tutti i campi obbligatori / ordini esaminati; se il denominatore è zero, la misura è non disponibile. La freshness misura l'età o il ritardo rispetto a una soglia esplicita. Un timestamp non prova da solo l'esattezza.

Gartner nel febbraio 2025 ha previsto l'abbandono, entro il 2026, del 60% dei progetti IA non supportati da dati adeguatamente preparati [S8]. È una previsione condizionata, non la percentuale osservata di tutti i progetti falliti. Non disponiamo di una verifica indipendente dell'esito. È più utile misurare il caso d'uso che generalizzare una statistica.

**Protocollo MANZO AI, proposta didattica.** Definisci domanda, utente, fonte autorevole, data di riferimento, calcolo, esito atteso e comportamento di astensione. Prepara un set di prova con risposte note e casi negativi: fonte mancante, duplicati, prezzo scaduto, richiesta non autorizzata. Valuta correttezza, citazione, rispetto dei permessi e astensione appropriata separatamente. Una risposta corretta ottenuta violando i permessi è un fallimento, non un successo. Non inviare dati reali riservati in servizi pubblici.

**Caso documentato — Moffatt v. Air Canada, 2024.** La decisione del Civil Resolution Tribunal della British Columbia riguarda una comunicazione tariffaria errata fornita da un chatbot. Il totale disposto è 812,02 CAD, di cui 650,88 CAD per danni, più altre voci [S9]. Il contesto è canadese: non dedurne direttamente una regola italiana. Per il nostro corso, la lezione è mantenere fonti autorizzate e verificare ciò che viene comunicato al cliente.

**Verifica ragionata.** Il copilota non trova la data promessa. La risposta appropriata è indicare il dato mancante e la procedura di verifica, non stimarlo senza avviso.

## Lettura 6 · Governare l'informazione e l'autonomia

*20 minuti · Autorizzazioni, tracciabilità e decisione go/no-go*

Il direttore vuole sapere se gli ordini sono redditizi; un addetto vuole sapere quali casse preparare. Entrambi possono accedere all'assistente, ma non per questo devono vedere le medesime informazioni. La comodità di un'interfaccia unica non autorizza accessi indiscriminati.

RBAC (Role-Based Access Control) assegna permessi a ruoli; ABAC (Attribute-Based Access Control) considera attributi come contesto, reparto e classificazione del dato. Il minimo privilegio impone di limitare gli accessi a quanto necessario per la funzione [S10]. Un assistente con credenziali tecniche non deve aggirare i permessi del singolo utente. Applica autorizzazione nel servizio che accede al dato e nel livello delle azioni; non delegarla al solo prompt. Separa lettura, proposta e scrittura. Un registro deve documentare l'azione e le evidenze necessarie senza memorizzare inutilmente informazioni personali.

OWASP tratta l'eccessiva agency come rischio di strumenti, autorizzazioni e autonomia oltre il necessario [S11]. Un assistente che prepara una bozza di nota di credito non dovrebbe poterla emettere senza il controllo appropriato. La supervisione umana deve essere sostanziale: informazioni sufficienti, tempo, competenza e potere di interrompere. Un pulsante di conferma cieco non è un controllo efficace.

Il GDPR, art. 5(1)(c)-(d), stabilisce minimizzazione ed esattezza dei dati personali [S12]. Un'architettura con fonti autorevoli può facilitare rettifiche e limitazione delle copie, ma non garantisce conformità. Finalità, base giuridica, conservazione, sicurezza e diritti richiedono valutazione specifica. L'AI Act art. 10 disciplina dati e governance dei dati per i sistemi ad alto rischio cui la disposizione si applica; non introduce indistintamente lo stesso obbligo per ogni copilota. La classificazione richiede la finalità prevista, i criteri dell'art. 6 e gli allegati. Il regolamento UE 2026/1744 modifica il calendario: per le sezioni 1-3 del capo III, 2 dicembre 2027 per i sistemi ad alto rischio ex art. 6(2) e allegato III, 2 agosto 2028 per quelli ex art. 6(1) e allegato I. Altri obblighi hanno date diverse [S13]. Consultare il testo vigente e un professionista per il caso concreto.

**Decisione.** Un processo che totalizza molti punti di maturità può essere comunque non autorizzabile. La fonte non verificata, l'accesso non autorizzato, l'assenza di controllo su scritture critiche e l'impossibilità di ricostruire il risultato sono condizioni bloccanti nel nostro laboratorio. Il punteggio è orientativo: non certifica la sicurezza. Un pilota circoscritto, in sola lettura con dati sintetici o adeguatamente autorizzati, può essere più appropriato di un rilascio operativo.

**Verifica ragionata.** Un addetto chiede al copilota il margine per cliente e non è autorizzato a vederlo. Il sistema deve negare l'accesso senza rivelare i valori, registrare l'evento secondo policy e indicare il canale autorizzato. La capacità tecnica di rispondere non costituisce un'autorizzazione.

## Laboratorio · Enterprise Control Room

140 minuti. Modalità individuale o gruppi di 3–4. Usare esclusivamente il caso sintetico o dati opportunamente autorizzati e minimizzati. Il laboratorio interattivo usa il caso sintetico; puoi salvare facoltativamente il contributo nel browser e riprenderlo nel progetto finale.

| Fase | Minuti | Consegna |
|---|---:|---|
| 0. Analisi di NASA, PHE, JPMorgan | 15 | Dato, interfaccia, limite delle evidenze, controllo proposto |
| 1. Mappa AS-IS | 25 | Attività, reparto, input/output, strumenti, tempi |
| 2. Diagnosi e quantificazione | 20 | Registro rischi R/V/L/M/P/D/S, stima e tre priorità |
| 3. Progetto TO-BE | 30 | Data owner, SoR, identificatori, regole e controlli |
| 4. Test di readiness e permessi | 30 | Cinque casi di prova, con almeno un diniego e un dato mancante |
| 5. Decisione e roadmap | 20 | Go/no-go motivato, azioni 30/60/90 giorni, dossier |

Codici originali: R ricopiatura; V versione; L latenza; M dato mancante; P dipendenza da persona; D definizione; S limite strumento. Aggiunta didattica: A autorizzazione. Un dato può avere un proprietario e una provenienza non dimostrata: registrare entrambi separatamente.

### Dossier e valutazione

Produrre una mappa, tre rischi prioritari con evidenze, registro delle fonti autorevoli, cinque test, matrice ruoli e permessi, calcolo economico riconciliato, decisione e roadmap. Rubrica proposta (0–4 per criterio; punteggio = livello/4 × peso): diagnosi e mappa 20; quantificazione 15; architettura e responsabilità 25; qualità dei test 15; governance 15; roadmap e motivazione 10. Totale 100. Superamento didattico: ≥75/100, almeno livello 2 in ogni criterio e nessuna condizione bloccante ignorata. Il livello 0 è assente, 1 generico, 2 applicato ma incompleto, 3 coerente ed evidenziato, 4 completo con limiti, eccezioni e verifica. La verifica finale comprende dieci scenari a risposta spiegata, cruciverba e restituzione ragionata (40 minuti). Il quiz non sostituisce la valutazione del dossier.

## Glossario professionale

| Termine | Definizione operativa |
|---|---|
| Silo | Perimetro informativo che ostacola un riuso legittimo |
| SSOT | Autorità contestuale della versione valida |
| SoR | Sistema autorevole di registrazione di un dominio |
| MDM | Governo dei dati anagrafici e delle identità |
| ERP / CRM / WMS / POS | Gestione risorse / relazioni clienti / magazzino / punto vendita |
| OLTP / OLAP | Elaborazione transazionale / analitica |
| Lineage | Provenienza e trasformazioni dei dati |
| Data contract | Accordo su schema, semantica, vincoli e cambiamenti |
| Data Owner / Steward / Custodian | Responsabilità di dominio / cura operativa / custodia tecnica |
| AS-IS / TO-BE | Processo attuale / processo obiettivo |
| Idempotenza | Ripetizione senza ulteriori effetti indesiderati |
| RAG | Generazione aumentata mediante recupero di informazioni |
| RBAC / ABAC | Controllo accessi basato su ruoli / attributi |
| Audit trail | Traccia degli eventi e delle modifiche |
| Readiness | Adeguatezza al caso d'uso, non certificazione |

## Fonti e limiti

Le fonti seguenti supportano i fatti specifici attribuiti. Le architetture, soglie, calcoli, esercizi e rubriche sono proposte MANZO AI, non risultati degli studi. Verifica tramite ricerca web del 9 dicembre 2026, non apertura integrale di ogni testo.

- **S1** NASA, Software Engineering Handbook, SWE-002: [unità di impulso e scambio informativo](https://swehb.nasa.gov/spaces/7150/pages/16449822/SWE-002%2B-%2BSoftware%2BEngineering%2BInitiative). Fonte istituzionale.
- **S2** Public Health England, [statement on delayed reporting, 4 ottobre 2020](https://www.gov.uk/government/news/phe-statement-on-delayed-reporting-of-covid-19-cases). Fonte primaria; non prova il meccanismo Excel.
- **S3** SEC, [News Digest, 19 settembre 2013](https://www.sec.gov/news/digest/2013/dig091913.htm). Fonte istituzionale; non attribuisce l'intera perdita agli spreadsheet. Rapporto task force originale individuato ma non analizzato integralmente.
- **S4** DAMA International, [DMBOK](https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/). Quadro professionale; volume integrale non consultato.
- **S5** SAP, [storia 1972–1980](https://www.sap.com/about/company/history/1972-1980.html). Fonte aziendale sulla propria storia.
- **S6** T. H. Davenport, [Putting the Enterprise into the Enterprise System](https://hbr.org/1998/07/putting-the-enterprise-into-the-enterprise-system), HBR 1998. Articolo professionale; lettura integrale da completare.
- **S7** Hershey Foods, [Annual Report 2000, SEC](https://www.sec.gov/Archives/edgar/data/47111/000105394901500005/d70393.htm). Fonte societaria primaria.
- **S8** Gartner, [Lack of AI-Ready Data Puts AI Projects at Risk](https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk), 26 febbraio 2025. Previsione commerciale, non esito misurato.
- **S9** Moffatt v. Air Canada, 2024 BCCRT 149; [CanLII Blog, novembre 2026](https://blog.canlii.org/2026/11/) per importi; [decisione indicata nel materiale originale](https://www.thesedonaconference.org/sites/default/files/meeting_paper/Moffet%20v%20AirCanada.pdf), da riesaminare integralmente. Verifica indiretta degli importi.
- **S10** NIST, [least privilege](https://csrc.nist.gov/glossary/term/least_privilege); [SP 800-53 Rev. 5](https://doi.org/10.6028/NIST.SP.800-53r5). Riferimento tecnico, non obbligo generale UE.
- **S11** OWASP, [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/). Guida tecnica di comunità.
- **S12** [GDPR, Regolamento UE 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679), art. 5. Fonte normativa.
- **S13** [AI Act, Regolamento UE 2024/1689 consolidato](https://eur-lex.europa.eu/eli/reg/2024/1689) e [Regolamento UE 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj). Fonte normativa; applicabilità da valutare caso per caso.

### Registro delle scelte editoriali

I due allegati originali restano immutati. Si mantiene il caso distributore e la variante ristorazione (comanda → cucina/bar → magazzino → cassa) come percorso di trasferimento. Le cifre Gartner sulla qualità, Panko sugli spreadsheet e SAP sul mercato sono escluse dal testo principale perché campioni, metodologie o formulazioni non sono sufficientemente approfonditi per questo livello. Le fonti secondarie originarie di Hershey e JPMorgan sono sostituite per le affermazioni utilizzate con documenti istituzionali o societari. Le localizzazioni e l'integrazione nativa sono state collaudate automaticamente; restano da svolgere revisione legale integrale, revisione linguistica indipendente, accessibilità manuale e test utenti.
