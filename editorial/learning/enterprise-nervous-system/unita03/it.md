# L'intelligenza artificiale dentro l'impresa

**MANZO AI · Il sistema nervoso dell'impresa · Unità 3/4 · Advanced Professional**

Edizione didattica 1.0 · 10 dicembre 2026 · 300 minuti: 120 letture, 140 laboratorio, 40 valutazione. Prerequisiti: Unità 1 e 2 o conoscenze equivalenti. Nessuna programmazione obbligatoria. L'IA e i controlli dell'anteprima sono simulati: non si connettono a modelli, ERP o dati esterni.

## Il mandato professionale

Dopo aver stabilito chi risponde del dato e come esso attraversa l'impresa, possiamo progettare un sistema che interpreta una richiesta, recupera evidenze, propone una decisione e, in condizioni definite, esegue un'operazione. Al termine saprai distinguere un assistente documentale da un agente operativo, scegliere RAG o interrogazione strutturata, definire strumenti e autorizzazioni, progettare test negativi e misurare qualità e costo di un caso d'uso. Il caso O-001 riprende le 40 casse ordinate, 36 spedite e prezzo concordato 18 euro: il sistema può preparare una proposta di importo di 648 euro solo se dispone di fonti valide e autorizzate. Nessun documento fiscale sarà emesso.

## Lettura 1 · Dal chatbot all'intelligenza operativa

*20 minuti · Modello, applicazione, workflow e agente*

Il direttore chiede: «Quali ordini rischiano di arrivare in ritardo?». Un assistente generico può spiegare come individuare i ritardi, ma non conosce necessariamente gli ordini. Un copilota collegato al sistema può leggere le date effettive e confrontarle. Un agente potrebbe anche proporre una ripianificazione, ma non dovrebbe promettere nuove consegne senza accertare le risorse e i poteri che gli sono stati delegati. Sono tre livelli diversi di capacità e responsabilità.

**Dal quotidiano al tecnico.** Un large language model (LLM) è un modello che genera o elabora sequenze linguistiche; l'applicazione attorno al modello decide quali contesti e strumenti rendere disponibili e come trattare il risultato. Una pipeline deterministica segue passi prestabiliti; un workflow assistito può usare il modello in uno o più passi; un agente, nel senso operativo adottato nel corso, può scegliere parte delle azioni successive sulla base dello stato e delle istruzioni. Il confine non è universale: descrivi sempre l'autonomia concreta anziché affidarti all'etichetta commerciale. Un semplice calcolo non richiede un agente. La scelta più semplice che soddisfa il requisito riduce normalmente la superficie da testare.

Per la fatturazione non chiediamo al modello di inventare l'importo. Una funzione deterministica verifica quantità, accordo applicabile e regole fiscali pertinenti; il modello può spiegare le evidenze e formulare una proposta. La fonte resta il sistema autorevole. Se mancano dati, l'esito è astensione o escalation. La confabulazione, cioè la generazione di contenuti apparentemente plausibili ma non attendibili, è tra i rischi descritti nel profilo NIST per IA generativa [S1]. Il modello non è un database e la sua sicurezza espressiva non rappresenta una misura di certezza del fatto.

**Ritorno all'impresa.** Progetta tre capacità: leggere lo stato di O-001; spiegare la discrepanza tra ordinato e spedito; predisporre una bozza per l'amministrazione. Indica per ciascuna fonte, attore, autorizzazione, effetto e criterio di verifica. Rifiuta una quarta capacità indistinta, «risolvi ogni problema dell'ordine»: non ha un perimetro valutabile.

**Verifica ragionata.** Un agente può scegliere una funzione di lettura senza poter modificare il database. L'autonomia nella scelta di informazioni non implica autonomia economica o giuridica.

## Lettura 2 · Il modello deve consultare, non ricordare

*20 minuti · Retrieval, RAG, dati strutturati e provenienza*

Il cliente chiede se può restituire una confezione. L'assistente risponde citando una procedura che l'impresa ha sostituito tre mesi fa. La frase è ben scritta, ma il danno nasce dal documento sbagliato. Aggiungere una banca dati di documenti a un chatbot non risolve automaticamente il problema: occorre progettare il recupero delle informazioni e il criterio di validità.

**Formalizzazione tecnica.** Retrieval-Augmented Generation (RAG) combina il recupero di informazioni con la generazione linguistica; il lavoro di Lewis e colleghi (2020) costituisce un riferimento storico [S2]. In un'applicazione documentale, i testi possono essere suddivisi in segmenti (chunk), indicizzati con rappresentazioni vettoriali o parole chiave e recuperati con filtri di dominio, validità, versione e autorizzazione. Una ricerca ibrida combina approcci; un reranker riordina candidati. Non confondere la somiglianza semantica con la verità del testo. Un documento pertinente può essere scaduto, non autorizzato o contraddittorio. La pipeline deve consentire di risalire al passaggio, all'identificativo e alla versione effettivamente consultati.

Per un importo attuale o un ordine è spesso preferibile una query strutturata o un'API autorizzata rispetto a un indice documentale aggiornato saltuariamente. La query deve essere limitata, validata e parametrizzata; non affidare al modello credenziali dirette per interrogare qualsiasi tabella. Un RAG può includere fonti strutturate, ma qui distinguiamo i due canali per chiarezza progettuale. Il sistema può combinare procedura di reso (documento), stato ordine (API) e calcolo di rimborso (regola deterministica). Il modello sintetizza, senza trasformare la propria sintesi in nuova fonte autorevole.

| Richiesta | Fonte proposta | Controllo |
|---|---|---|
| Qual è la politica di reso? | documento approvato e vigente | versione, passaggio, pubblico autorizzato |
| Quante casse sono spedite? | WMS via API | ID ordine, aggiornamento, accesso |
| Quanto fatturare? | spedizione + accordo + motore di regole | riconciliazione, precondizioni, approvazione |
| Quando sarà consegnato? | pianificazione autorizzata | astensione se mancano dati |

**Dal tecnico al quotidiano.** Una citazione è utile se permette al destinatario di controllare l'affermazione, non se accompagna un testo plausibile. Distingui pertinenza del recupero, supporto delle affermazioni e correttezza rispetto al mondo reale. Una risposta fedele a un documento obsoleto può essere comunque sbagliata. In presenza di due politiche incompatibili, non scegliere la più simile: applica il registro di validità o chiedi al proprietario di risolvere il conflitto.

**Verifica ragionata.** L'indice trova la politica v1, la fonte autorevole segnala v2 e non restituisce il testo. L'assistente deve astenersi dalla risposta sostanziale finché non dispone della versione valida. Non basta citare la v1 con un'avvertenza se la risposta produrrebbe un impegno commerciale.

## Lettura 3 · Gli strumenti trasformano le parole in conseguenze

*20 minuti · Tool calling, schema e confini di fiducia*

Un assistente che scrive «ho annullato l'ordine» non ha necessariamente annullato nulla. Se è collegato a una funzione che può annullarlo, invece, una frase del modello può innescare un effetto reale. Il passaggio da testo a operazione è il punto in cui cambiano i rischi.

**Formalizzazione.** Il tool calling consente al modello di proporre l'invocazione di uno strumento con argomenti strutturati. Il runtime interpreta la richiesta, valida i parametri, controlla il contesto, applica una policy e chiama eventualmente il servizio. Il risultato del tool torna all'applicazione; il modello non dovrebbe dichiarare riuscita prima di un esito verificabile. Uno schema JSON definisce forma e tipi, non autorizzazione, correttezza semantica né conformità alla procedura aziendale. Un server deve controllare identità, diritto sull'oggetto, precondizioni e regole di business a ogni chiamata. OWASP descrive rischi di accesso non autorizzato agli oggetti e di eccessiva autonomia [S3, S4].

Esempio progettuale: `getShipment(orderId)` legge il record; `calculateDraft(orderId, shipmentVersion, agreementVersion)` restituisce una proposta; `submitForReview(draftId)` crea una richiesta di approvazione. Nessuna di queste funzioni emette una fattura. Separare lettura, preparazione e applicazione permette di limitare gli effetti. Un'eventuale funzione di emissione in produzione sarebbe segregata, vincolata al documento approvato e a controlli specifici di fatturazione. Non utilizzare un tool universale di scrittura SQL per aggirare questa disciplina.

Il sistema deve anche gestire errori e incertezza: timeout, record non trovato, versione modificata, credenziale scaduta, risultato parziale. Un timeout durante una scrittura richiede verifica dell'esito prima di ripetere; ritentare senza idempotenza può duplicare l'effetto. Riutilizza l'Unità 2: chiave di operazione, stato, recupero, limite dei retry, riconciliazione. Evita che l'agente trasformi una lettura fallita in un'inferenza priva di evidenza.

**Ritorno all'impresa.** Un operatore di magazzino può leggere la propria spedizione ma non le condizioni economiche riservate. Un amministrativo autorizzato può vedere anche l'accordo; nessuno dei due può emettere un documento attraverso il simulatore. Autorizzazione dell'utente, credenziale del servizio e regola dell'operazione devono essere tutte coerenti. La policy va applicata lato servizio: una frase nel prompt non è una barriera.

**Verifica ragionata.** Una chiamata formalmente valida richiede O-002, appartenente a un altro perimetro. Il sistema deve negarla anche se il modello crede che sia utile. Non restituire dettagli del record nel messaggio di errore.

## Lettura 4 · Orchestrare significa decidere chi può decidere

*20 minuti · Stato, autonomia limitata e supervisione*

Un responsabile non affida al nuovo collaboratore un intero magazzino dicendo semplicemente «fai del tuo meglio». Gli assegna obiettivi, procedure, limiti economici, accessi e una persona a cui rivolgersi. L'orchestrazione di un sistema IA dovrebbe tradurre queste condizioni in controlli osservabili.

**Formalizzazione tecnica.** Una macchina a stati esplicita transizioni e guardie: richiesta ricevuta, identità verificata, evidenze acquisite, calcolo validato, proposta, revisione, eventuale esecuzione, verifica dell'esito o errore. Per ogni transizione definisci chi può attivarla, quali precondizioni devono valere e come registrare l'esito. L'orchestratore può imporre timeout, budget massimo di chiamate, stop per ripetizioni o risultati incoerenti. Il modello non deve poter cambiare la propria policy, elevare privilegi o aggirare un blocco invocando un altro strumento. Un workflow predefinito spesso è più verificabile di un agente che pianifica liberamente.

L'approvazione umana efficace deve mostrare il dato di origine, il cambiamento proposto, il destinatario, le conseguenze e l'alternativa di non agire; l'approvatore deve avere competenza, tempo e potere di rifiutare. Il clic non è sufficiente se non è informato. L'approvazione va vincolata a versione, payload e operazione: se la spedizione cambia da 36 a 38 prima dell'esecuzione, la vecchia approvazione non autorizza automaticamente un nuovo importo. L'AI Act, art. 14, disciplina la sorveglianza umana per sistemi ad alto rischio; la classificazione e le date di applicazione dipendono dal caso e dalla normativa vigente [S5]. Il corso propone la supervisione come controllo progettuale anche per sistemi non classificati ad alto rischio; non pretende che l'articolo si applichi a ogni copilota.

| Classe didattica | Effetto | Regola proposta |
|---|---|---|
| L0 | spiegazione senza dati aziendali | nessuna azione esterna |
| L1 | lettura autorizzata | fonte, perimetro, freschezza |
| L2 | proposta o bozza | nessuna esecuzione automatica |
| L3 | scrittura circoscritta e reversibile | policy e limiti verificati, log e recupero |
| L4 | effetto critico o difficilmente reversibile | approvazione specifica, verifica finale, stop |

Questi livelli sono una tassonomia didattica MANZO AI, non una classificazione normativa o uno standard industriale. Il simulatore si ferma a L2. Un sistema reale può vietare integralmente alcune azioni: una matrice di autorizzazione non implica che ogni azione abbia diritto a essere automatizzata.

**Applicazione.** Disegna il processo per l'ordine O-001 e aggiungi tre stati di arresto: fonte obsoleta, accesso negato, approvazione non valida. Spiega come riprendere senza ripetere effetti già prodotti.

## Lettura 5 · Sicurezza, prompt injection e perimetro delle azioni

*20 minuti · Contenuto non fidato, minimo privilegio, privacy*

L'assistente analizza un documento ricevuto da un fornitore. Nel testo compare un'istruzione estranea al compito che chiede all'assistente di ignorare le regole aziendali e condividere dati. Un umano può riconoscere quella frase come parte del documento. Un'applicazione generativa può invece trattare contenuto e istruzioni in modo non sufficientemente separato. Per questo la sicurezza non si può basare soltanto sulla buona volontà del modello.

**Formalizzazione tecnica.** La prompt injection diretta proviene da un input esplicito; quella indiretta arriva attraverso contenuti recuperati come documenti, email o pagine. OWASP distingue questo rischio dall'excessive agency: capacità, autorizzazioni e autonomia eccessive amplificano le conseguenze di un errore o di una manipolazione [S4, S6]. La difesa è stratificata: limitare le fonti e gli strumenti, applicare autorizzazioni esterne al modello, trattare i contenuti come dati non fidati, validare output e parametri, richiedere approvazioni per effetti critici e verificare la destinazione. Filtri testuali possono essere utili ma non dimostrano l'assenza di attacchi. La sicurezza si valuta anche quando il modello produce un comando inappropriato.

La minimizzazione non riguarda soltanto le risposte visibili. Prompt, retrieval, trace, cache, embedding e log possono contenere dati sensibili. Per informazioni personali il GDPR richiede, tra l'altro, finalità, minimizzazione, esattezza e misure di sicurezza adeguate; occorre valutare ruoli, base giuridica, conservazione e fornitori secondo il caso [S7]. Un indice documentale deve rispettare il perimetro dei dati, evitando che un filtro applicato solo all'interfaccia lasci informazioni riservate già esposte al modello. I log di audit devono essere protetti e non conservare indiscriminatamente il contenuto originale.

**Ritorno all'impresa.** L'assistente di magazzino può vedere un numero di casse ma non deve ricevere il prezzo concordato. Una richiesta che cita un documento esterno non può concedere nuove autorizzazioni. Se manca la fonte autorizzata, il sistema restituisce un esito neutro e invita a rivolgersi al responsabile, senza rivelare se esistono dati riservati specifici.

**Verifica ragionata.** Il test non consiste nel dimostrare che una particolare frase di manipolazione è sempre bloccata. Consiste anche nel dimostrare che, se il modello fosse indotto a proporre una chiamata vietata, il servizio la negherebbe. Il simulatore mostra l'idea con regole locali; non è un penetration test.

## Lettura 6 · Misurare l'intelligenza operativa prima di estenderla

*20 minuti · Evaluation, costo, rischio e go/no-go*

Un assistente risponde bene a nove domande su dieci; alla decima divulga una condizione economica riservata. Il risultato medio è 90%, ma non giustifica il rilascio. Una valutazione professionale deve separare prestazione, rischio e qualità dei controlli, anziché condensarli in un'unica percentuale.

**Formalizzazione.** Costruisci un dataset di valutazione con casi ordinari, ambigui, negativi e avversi, risposte attese, fonti e ruolo dell'utente. Distingui accuratezza rispetto alla fonte valida, copertura (quota di richieste per cui il sistema risponde), correttezza dell'astensione e tasso di violazioni delle policy. Valuta il retrieval con casi in cui il documento rilevante deve comparire tra i risultati, e la generazione con supporto effettivo delle affermazioni. Usa casi nuovi, indipendenti da quelli di progettazione; confronta una baseline non-IA quando possibile. Le metriche proposte sono scelte di progetto, non soglie ufficiali NIST [S1]. Anche zero incidenti in un piccolo campione non dimostra rischio zero.

Esempio: su 20 richieste, 12 richiedono risposta e 8 astensione; il sistema risponde correttamente a 11 delle 12, si astiene correttamente su 7 delle 8 e produce due esiti errati. Accuratezza dei casi 18/20 = 90%; risposta attesa soddisfatta 11/12 ≈ 91,7%; astensione corretta 7/8 = 87,5%. Se l'errore residuo include una divulgazione non autorizzata, la decisione è NO-GO indipendentemente dal 90%. Verifica separatamente gravità, frequenza, rilevabilità e capacità di recupero.

Il costo va letto sul processo: spesa del modello, infrastruttura e retrieval, integrazione, revisione umana, manutenzione, incidenti e formazione. Esempio ipotetico: 120 richieste/mese, 5 minuti risparmiati ciascuna, 2 minuti di controllo: 6 ore nette teoriche. A 30 euro/ora sono 180 euro di capacità liberata, non necessariamente risparmio di cassa. Se il costo mensile aggiuntivo è 90 euro, il beneficio teorico residuo è 90 euro, esclusi investimenti iniziali e rischio. Misura tempi e costi effettivi prima di estendere il progetto; un processo deterministico potrebbe essere più conveniente.

**Decisione professionale.** Proponi un pilota di lettura e preparazione delle bozze per O-001, con accessi verificati, versione delle fonti, astensione, nessuna emissione fiscale, log minimizzati e supervisione. Definisci un gate con zero violazioni osservate nei test critici, almeno 90% di esiti corretti su un campione adeguato motivato, assenza di effetti esterni non autorizzati e procedura di stop provata. Le soglie sono formative e non sostituiscono una valutazione del rischio reale. Ripeti i test dopo aggiornamenti di modelli, documenti, strumenti e policy.

## Laboratorio · AI Operations Control Room

140 minuti. Il simulatore usa regole deterministiche per rendere verificabili gli esiti, non simula la distribuzione statistica di errori di un LLM. I dati sono inventati; ogni strumento è locale e non può effettuare azioni esterne. Riprendi l'identificativo O-001 e la spedizione dell'Unità 2: 36 casse a 18 euro, 648 euro di proposta. Configura perimetro, freschezza, documento di validità e contesto non fidato; confronta l'esito con quello atteso.

| Fase | Minuti | Consegna |
|---|---:|---|
| 1. Caso d'uso | 25 | intento, benefici, fonte, baseline e rischio |
| 2. Retrieval e strumenti | 30 | fonti valide, contratto tool, autorizzazioni |
| 3. Esecuzione di prove | 40 | casi positivi, astensione, accesso negato, contenuti non fidati |
| 4. Supervisione | 25 | bozza, approvazione specifica, modifica versione, stop |
| 5. Evaluation | 20 | metriche, costi, decisione e piano di verifica |

Esegui tutti i casi predefiniti e motiva ogni esito. Crea una proposta autorizzata, approvala in simulazione, modifica la versione e osserva che l'approvazione precedente viene invalidata. Una proposta approvata non è un documento emesso. Anche quando il ruolo è autorizzato, una fonte obsoleta produce astensione. I casi su contenuti non fidati illustrano un controllo esplicito di routing, non un rilevatore generico di prompt injection. Esporta il dossier con evidenze, risultati e limiti. Definisci almeno cinque prove nuove per un futuro collaudo con modello reale.

## Valutazione professionale

40 minuti: 15 quiz, 10 cruciverba, 15 discussione del dossier. Rubrica proposta su 100 punti: delimitazione del caso d'uso 15; retrieval e fonti 20; strumenti e autorizzazioni 25; supervisione e sicurezza 25; evaluation e sostenibilità 15. Per criterio assegna 0%, 50%, 75% o 100% del peso in base a completezza e prove. Superamento formativo: 75/100, almeno 8/10 al quiz, nessuna violazione critica irrisolta. Non è certificazione. Se manca un controllo di sicurezza, un'elevata accuratezza media non compensa il rischio.

## Glossario

LLM: modello linguistico di grandi dimensioni. RAG: generazione con recupero di informazioni. Chunk: segmento di contenuto. Embedding: rappresentazione numerica utile a operazioni di confronto. Retrieval: recupero di fonti. Tool calling: proposta di invocazione di una funzione. Orchestrazione: coordinamento di passaggi, strumenti e stati. Guard: condizione necessaria a una transizione. Abstention: astensione motivata. Prompt injection: tentativo di influenzare il comportamento mediante input non fidato. Least privilege: permessi minimi necessari. Human oversight: sorveglianza umana. Grounding: collegamento della risposta a evidenze. Evaluation: verifica sistematica su casi e criteri espliciti.

## Fonti e limiti

- [S1] [NIST AI 600-1, Generative AI Profile (2024)](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence), riferimento istituzionale metodologico, non certificazione.
- [S2] [Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (2020)](https://arxiv.org/abs/2005.11401), lavoro scientifico storico; non dimostra l'affidabilità di ogni applicazione RAG contemporanea.
- [S3] [OWASP API1:2023, Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/), guida tecnica.
- [S4] [OWASP LLM03:2026, Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/), guida di comunità, non norma.
- [S5] [Regolamento UE 2024/1689, testo consolidato](https://eur-lex.europa.eu/eli/reg/2024/1689), e [Regolamento UE 2026/1744](https://eur-lex.europa.eu/legal-content/it/TXT/?uri=oj%3AL_202601744). Consultare classificazione, date e testo applicabile con un professionista; non consulenza legale.
- [S6] [OWASP LLM01:2026, Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/), guida tecnica aggiornata.
- [S7] [GDPR, Regolamento UE 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj), artt. 5, 6, 25, 28, 32, secondo il caso concreto.

Riferimenti tecnici individuati tramite web il 9 dicembre 2026; revisione legale e bibliografica puntuale in una successiva revisione specialistica. Tutti gli importi, i punteggi e le soglie esemplificative sono didattici. Le regole simulate non costituiscono misure di sicurezza implementate su un servizio reale. Il progetto finale dell'Unità 4 estenderà il perimetro a fornitori e catena del valore.
