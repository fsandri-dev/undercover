# Appunti — AI FDE

Raccolta progressiva di concetti, esempi e domande dal corso **AI FDE: The Forward Deployed Engineer & Agentic AI Architect**.

## Fondamenti: che cos'è un LLM

La slide distingue tre livelli che spesso vengono confusi:

| Livello | Che cos'è | Esempio |
| --- | --- | --- |
| **Prodotto** | L'applicazione che una persona usa per svolgere un compito. Può includere un'interfaccia, una cronologia e altre funzionalità. | ChatGPT, Claude Code, Atlassian Rovo. |
| **Software e piattaforme** | Il codice e i servizi che permettono di accedere ai modelli e gestirne l'esecuzione. | OpenAI Platform, AWS Bedrock, OpenRouter. |
| **LLM** | Il modello linguistico vero e proprio: una rete neurale con parametri appresi durante l'addestramento. | Le famiglie di modelli GPT, Claude e Gemini. |

Il prodotto non coincide con il modello: uno stesso modello può essere usato in prodotti diversi, e un prodotto può usare più modelli.

**Esempio:** ChatGPT è un prodotto con cui l'utente interagisce; GPT è una famiglia di modelli che può alimentare funzionalità del prodotto. La piattaforma e il software sottostanti gestiscono l'accesso e l'esecuzione del modello.

I servizi del livello intermedio non fanno tutti esattamente la stessa cosa: per esempio, **OpenRouter** funziona anche da intermediario, instradando le richieste verso fornitori di modelli. Quindi una piattaforma di accesso non necessariamente esegue essa stessa tutti i modelli che rende disponibili.

La slide descrive l'LLM come uno **“statistical pattern matcher”**: individua e sfrutta regolarità statistiche apprese dai dati. È una semplificazione utile: i modelli possono rappresentare relazioni complesse e svolgere compiti articolati, ma generare una risposta plausibile non garantisce che sia vera.

## Inferenza

L'**inferenza** è l'utilizzo di un modello già addestrato per ottenere un risultato a partire da un input.

Per esempio:

1. Scrivi: «Qual è la capitale dell'Italia?».
2. Il software prepara il testo e lo invia al modello.
3. Il modello calcola quali token potrebbero seguire il contesto; una strategia di generazione ne seleziona uno.
4. Il processo si ripete, aggiungendo token, fino a completare la risposta, ad esempio: «La capitale è Roma.»

**Differenza dall'addestramento:** durante il training il modello modifica i propri parametri per apprendere dai dati; durante la normale inferenza usa quei parametri senza aggiornarli. L'inferenza richiede comunque potenza di calcolo e può avere un costo.

## Token

Un **token** è un'unità in cui il testo viene suddiviso prima di essere elaborato dal modello. Un token può corrispondere a una parola intera, a una parte di parola, a punteggiatura o ad altri frammenti di testo.

Per esempio, una parola lunga come «assicurazione» *potrebbe* essere divisa in più parti. La divisione esatta dipende dal **tokenizer**, il componente che converte testo in token e viceversa: non bisogna quindi assumere che una parola corrisponda sempre a un token.

I token sono importanti perché:

- **Contesto:** il modello ha un limite alla quantità di token che può elaborare in una richiesta, considerando input e output secondo le regole del modello.
- **Costi:** molti servizi tariffano separatamente i token in ingresso e quelli generati in uscita.
- **Generazione:** un LLM testuale genera generalmente la risposta un token alla volta, sulla base del contesto disponibile.

## Transformer

Il **Transformer** è un'architettura di rete neurale alla base di molti LLM. Non è un prodotto né un singolo modello: è un modo di organizzare il modello.

Una sua componente centrale è l'**attention**, un meccanismo che permette al modello di valutare quali parti del contesto siano rilevanti per elaborare ciascun token. Per esempio, nella frase «Maria ha preso l'ombrello perché pioveva», il contesto aiuta a collegare l'ombrello alla pioggia.

In modo semplificato, il modello trasforma i token in rappresentazioni numeriche, le elabora attraverso più strati Transformer e calcola una distribuzione di probabilità per il token successivo. Durante l'addestramento impara i parametri che rendono queste previsioni utili.

## Come si collegano

```text
Utente → prodotto → software di inferenza → modello Transformer
                                            ↓
                         previsioni sui token successivi
                                            ↓
Utente ← prodotto ← risposta ricostruita dai token generati
```

In breve: il **Transformer** descrive l'architettura, l'**LLM** è il modello addestrato, l'**inferenza** è il suo utilizzo e i **token** sono le unità con cui il testo viene elaborato e generato.

## Da GPT a ChatGPT: sei elementi

La slide presenta sei meccanismi che aiutano a trasformare un modello linguistico in un assistente conversazionale. Alcuni riguardano il **modello e il suo addestramento**, altri il **software che lo circonda**: non sono necessariamente sei funzioni indipendenti.

### 1. Autoregressione

Un LLM autoregressivo genera una risposta un token alla volta:

1. Prevede una distribuzione di probabilità per il prossimo token.
2. Un token viene selezionato e aggiunto alla sequenza.
3. Il modello usa la sequenza aggiornata per prevedere il token successivo.
4. Il ciclo continua fino alla conclusione della risposta o al raggiungimento di un limite.

Per esempio, dopo «La capitale d'Italia è», il modello potrebbe generare « Roma» e poi un punto. È un esempio illustrativo: la suddivisione effettiva dipende dal tokenizer.

### 2. Chat

Per comportarsi come un assistente, un modello può essere ulteriormente addestrato con esempi di conversazioni e a seguire istruzioni. I messaggi sono organizzati per **ruolo**, ad esempio:

```text
Utente: Ciao, cos'è un token?
Assistente: È un'unità di testo elaborata dal modello.
Utente: Può essere parte di una parola?
Assistente: Sì, può esserlo.
```

Questa struttura aiuta il modello a distinguere ciò che dice l'utente dalla risposta attesa. Il formato preciso dipende dal modello e dalla piattaforma.

### 3. Ragionamento

Alcuni modelli sono addestrati o ottimizzati per affrontare problemi complessi attraverso passaggi intermedi prima di produrre una risposta. La slide illustra l'idea con esempi di addestramento che includono una fase di ragionamento.

Anche in questo caso il modello genera token; il funzionamento concreto varia tra modelli e i passaggi intermedi non sono necessariamente mostrati all'utente. Inoltre, una risposta che sembra ben ragionata può comunque contenere errori.

### 4. Cronologia della conversazione

Per rispondere tenendo conto dei messaggi precedenti, l'applicazione può includere nella richiesta la **cronologia** della chat, o una sua parte. Questo permette una sorta di memoria a breve termine:

```text
Utente: Il mio cane si chiama Milo.
Assistente: Piacere di conoscere Milo!
Utente: Come si chiama il mio cane?
Assistente: Milo.
```

Il modello può rispondere perché l'informazione è presente nel contesto inviatogli, non perché abbia necessariamente modificato i propri parametri. La cronologia può essere abbreviata o riassunta per rispettare i limiti di contesto; eventuali funzioni di memoria persistente sono un meccanismo distinto.

### 5. Contesto

Il **contesto** comprende le informazioni disponibili al modello per una richiesta: istruzioni, messaggi della conversazione e, se forniti, documenti o altri dati pertinenti.

Per esempio, per rispondere a una domanda su una polizza, l'applicazione può includere nel contesto il testo delle condizioni assicurative. Questo può rendere la risposta più pertinente, ma non ne garantisce la correttezza: contano anche la qualità delle informazioni e il modo in cui vengono interpretate.

La cronologia è quindi **una possibile parte del contesto**; il contesto è un concetto più ampio.

### 6. Strumenti (*tools*)

Gli strumenti estendono le capacità dell'assistente oltre la sola generazione di testo. A seconda di ciò che l'applicazione rende disponibile, possono per esempio cercare informazioni sul web, eseguire un calcolo o interrogare un database.

Un flusso tipico è:

1. L'utente chiede un'informazione.
2. Il modello propone una chiamata a uno strumento disponibile.
3. Il software esegue la chiamata e restituisce il risultato al modello.
4. Il modello usa il risultato per formulare la risposta.

Il modello non esegue autonomamente codice o ricerche solo perché genera testo: servono strumenti collegati e un'applicazione che ne gestisca l'esecuzione e i permessi.

## Token e finestra di contesto

La slide approfondisce come i token vengono utilizzati in una richiesta e come incidono su spazio disponibile e costi.

### Quanto è grande un token?

La slide propone come stima **circa tre quarti di parola per token**, soprattutto come riferimento indicativo per il testo inglese. Non è una regola universale: lingua, contenuto e tokenizer cambiano il risultato. In italiano, nel codice o con caratteri particolari il rapporto può essere diverso. Per conoscere il numero effettivo occorre usare il tokenizer del modello.

### Token di input e di output

- **Input:** tutto ciò che viene fornito al modello per la richiesta. Può comprendere istruzioni di sistema (*system prompt*), definizioni degli strumenti disponibili, cronologia, domanda dell'utente (*user prompt*) e documenti o altri dati pertinenti.
- **Output:** i token generati dal modello, per esempio quelli che compongono la risposta. A seconda del servizio, anche token di ragionamento non visibili possono essere conteggiati nell'output.

Durante la generazione autoregressiva, ogni token prodotto entra nella sequenza usata per prevedere il successivo. Questo non significa necessariamente che venga fatturato di nuovo come input: la contabilizzazione dipende dal servizio.

### Finestra di contesto (*context window*)

È la quantità massima di token che il modello può prendere in considerazione in una richiesta. In genere lo spazio è condiviso tra input e output; possono inoltre esserci limiti separati sulla lunghezza dell'output.

**Esempio illustrativo:** con una finestra di 10.000 token, se l'input ne occupa 8.000, rimangono al massimo 2.000 token per la generazione, sempre nel rispetto degli eventuali limiti specifici del servizio. Anche cronologia, istruzioni e definizioni degli strumenti occupano spazio.

Se il contenuto è troppo lungo, l'applicazione può doverlo ridurre, riassumere o selezionare; altrimenti la richiesta può essere rifiutata. Una finestra più grande non garantisce che ogni dettaglio venga sempre usato correttamente.

### Costi e prompt caching

I prezzi delle API sono spesso indicati **per milione di token**, con tariffe diverse per input e output. Per esempio, con prezzi ipotetici di 2 € per milione di token di input e 8 € per milione di output, una richiesta con 1.000 token in input e 500 in output costerebbe:

```text
Input:  1.000 / 1.000.000 × 2 € = 0,002 €
Output:   500 / 1.000.000 × 8 € = 0,004 €
Totale:                              0,006 €
```

Il **prompt caching** consente, quando supportato, di riutilizzare l'elaborazione di parti ripetute dell'input, spesso riducendo costo e latenza. Non è automatico né sempre applicabile: condizioni, durata della cache e tariffe dipendono dal fornitore.

Per esempio, se un fornitore applica uno **sconto del 25%** ai token di input letti dalla cache, una porzione di prompt che normalmente costerebbe 0,004 € costerebbe 0,003 €: il suo costo si riduce di un quarto. Lo sconto effettivo varia tra servizi e non si applica necessariamente all'intera richiesta o ai token di output.

Come sottolinea la slide, è utile controllare i costi, ma senza perdere di vista la **qualità della risposta**: il minor numero di token non coincide necessariamente con il risultato migliore.

## Che cos'è un agente AI?

La slide presenta tre definizioni di **agente**, non di LLM: il modello è una componente dell'agente, mentre l'agente è un sistema più ampio.

1. **Definizione attribuita a Sam Altman:** sistemi AI capaci di svolgere lavoro per una persona in modo indipendente.
2. **Definizione indicata dalla slide come consenso di inizio 2025:** sistemi AI in cui un LLM controlla il flusso di lavoro, decidendo come procedere.
3. **Definizione presentata per fine 2025:** un **LLM con strumenti, inserito in un ciclo, per raggiungere un obiettivo** (*an LLM with tools in a loop to achieve a goal*).

Quest'ultima è una definizione pratica, non l'unica possibile. I suoi elementi sono:

- **Obiettivo:** il risultato richiesto, per esempio correggere un bug.
- **LLM:** interpreta il compito e, sulla base delle informazioni disponibili, propone il passo successivo.
- **Strumenti:** permettono di interagire con l'ambiente, ad esempio leggere file o eseguire test.
- **Ciclo (*loop*):** il sistema esegue un'azione consentita, restituisce il risultato al modello e ripete il processo fino alla conclusione, a un limite o alla necessità di intervento umano.

**Esempio:** per correggere un bug, l'agente può leggere il codice, proporre una modifica, eseguire i test e, se falliscono, usare il risultato per tentare una correzione. Il software che lo circonda gestisce le chiamate agli strumenti e i permessi.

Rispetto a una singola risposta in chat, il tratto distintivo è quindi la possibilità di **compiere più passi e adattarli ai risultati**. L'autonomia non è assoluta: dipende dagli strumenti e dai limiti configurati e può prevedere approvazioni umane.

## Che cos'è un harness?

La definizione adottata dal corso riassume il rapporto così:

```text
Agente = LLM + strumenti + ciclo + obiettivo
       = LLM + harness
```

In questa rappresentazione, l'**harness** comprende ciò che circonda il modello e gli consente di perseguire un obiettivo più complesso: strumenti, ciclo di esecuzione e gestione dell'obiettivo, insieme alle altre componenti di supporto. L'obiettivo può essere dato dall'utente; non deve necessariamente essere stabilito dall'harness.

Un **agent harness** è l'insieme di software, strumenti e regole che circondano un modello e gli permettono di operare come agente in un ambiente. Se il modello decide cosa proporre, l'harness organizza l'esecuzione, fornisce le informazioni e gli strumenti disponibili e gestisce i risultati.

Può comprendere:

- **Istruzioni e contesto**, che indicano all'agente il suo compito e le informazioni pertinenti.
- **Strumenti**, per esempio per leggere file, interrogare un servizio o eseguire codice.
- **Ciclo di esecuzione**, che invia la richiesta al modello, gestisce le chiamate agli strumenti e gli restituisce i risultati per proseguire.
- **Controlli e limiti**, come permessi, validazioni e richieste di approvazione.
- **Monitoraggio e gestione degli errori**, per registrare cosa accade e affrontare eventuali problemi.

**Esempio:** un agente di coding riceve la richiesta «correggi questo bug». Il modello può proporre di leggere un file; l'harness esegue la lettura se consentita e gli restituisce il contenuto. Il modello può poi proporre una modifica e l'esecuzione dei test, sempre entro i permessi previsti.

La distinzione è importante: **modello e harness non sono la stessa cosa**. Lo stesso modello, con strumenti, istruzioni o limiti diversi, può ottenere risultati diversi. Anche nelle valutazioni (*evals*) l'harness e le condizioni di prova influenzano il risultato: un benchmark non misura necessariamente il solo modello isolato.

### Come comunicano utente, harness, LLM e strumenti

La slide mostra l'harness come software centrale che collega gli altri componenti:

```text
Utente ↔ Software (harness) ↔ LLM
                  ↕
              Strumenti
       (web, database, codice...)
```

In un flusso tipico:

1. **L'utente** invia una richiesta all'applicazione.
2. **L'harness** prepara il contesto e lo invia all'LLM, insieme alle descrizioni degli strumenti disponibili.
3. **L'LLM** può proporre una chiamata a uno strumento, specificando quale usare e con quali argomenti.
4. **L'harness** verifica i permessi, esegue la chiamata se consentita e riceve il risultato. Se necessario, può chiedere un'approvazione all'utente.
5. **L'harness** restituisce il risultato all'LLM, che può proporre un altro passo o formulare la risposta finale.
6. **L'harness** presenta la risposta all'utente.

Per esempio, alla domanda «Che tempo fa a Roma?», il modello può proporre di usare uno strumento di ricerca; è il software a eseguire la ricerca e a passare il risultato al modello, che può quindi rispondere. Senza uno strumento adatto e i relativi permessi, il modello non può effettuare quella ricerca.

In breve: **l'LLM propone; l'harness orchestra ed esegue le chiamate consentite**. Le responsabilità precise possono variare secondo l'implementazione.

## Framework per agenti

Un **agent framework** è una libreria o insieme di componenti che aiuta a costruire agenti, fornendo astrazioni per operazioni ricorrenti. Senza un framework si possono usare direttamente le API degli LLM, ma spesso bisogna scrivere più codice ripetitivo (*boilerplate*), per esempio per gestire chiamate agli strumenti e passaggi del ciclo.

Un framework può aiutare a costruire parti dell'**harness**, ma non coincide necessariamente con l'intero harness: l'applicazione aggiunge le proprie istruzioni, strumenti, regole e configurazione.

### Funzioni comuni

- **Tool calling:** definire strumenti e gestire le richieste del modello per utilizzarli.
- **Agent loop:** coordinare i passaggi tra modello, strumenti e risultati.
- **Output strutturati:** ottenere e validare risposte in un formato previsto, per esempio JSON con campi definiti.
- **MCP (*Model Context Protocol*):** uno standard per collegare applicazioni AI a strumenti e fonti di contesto; il supporto concreto varia tra framework.

### Dal più leggero al più completo

I framework si collocano su uno spettro:

- **Leggeri:** forniscono pochi componenti e lasciano più scelte allo sviluppatore.
- **Opinionated e batteries-included:** propongono un modo più definito di costruire l'applicazione e includono più funzionalità pronte, in cambio di possibili vincoli o maggiore complessità.

Tra le funzionalità aggiuntive possono esserci strumenti integrati, **guardrail** (controlli e limiti), **osservabilità** (tracce e misurazioni di ciò che accade), **sandbox** (ambienti isolati per eseguire operazioni) e **human in the loop** (coinvolgimento umano, per esempio per approvare un'azione).

Il messaggio della slide è che la scelta del framework non è necessariamente la decisione più importante: molti coprono esigenze simili. Conviene valutare le differenze rispetto al progetto, senza dare per scontato che ogni framework includa tutte le funzioni o che una funzione sia sicura solo perché disponibile.

### Esempi sullo spettro dei framework

La slide colloca queste opzioni, **indicativamente**, dal maggiore controllo manuale a un approccio più strutturato e ricco di funzionalità:

1. **Chiamate dirette all'LLM:** non sono un framework; lasciano allo sviluppatore la gestione di gran parte del codice dell'agente.
2. **Componenti core di LangChain:** elementi componibili con cui costruire la propria soluzione.
3. **LangGraph:** strumenti per definire e gestire flussi di lavoro con stato, anche articolati in più passaggi.
4. **Strands Agents:** un SDK per costruire agenti e collegarli a strumenti.
5. **Framework general-purpose nella zona intermedia:** OpenAI Agents SDK, LangChain `create_agent`, Google ADK, Agno, Mastra e Pydantic AI.
6. **CrewAI:** framework orientato anche all'organizzazione di più agenti.
7. **LangChain Deep Agents:** offre componenti di livello più alto per agenti che affrontano compiti articolati.
8. **Claude Agent SDK:** SDK con un approccio più completo e strutturato alla costruzione di agenti.

La posizione nello spettro rappresenta la prospettiva della slide, **non una classifica di qualità**: funzionalità e API evolvono, e la scelta dipende da quanto controllo e quante funzionalità pronte servono al progetto.

## Coding agent: `AGENTS.md` e progressive disclosure

`AGENTS.md` è un file Markdown che può fornire a un **coding agent** il contesto del repository e le istruzioni da seguire. La slide consiglia istruzioni chiare e concise, indicazioni positive quando possibile, uso moderato di `IMPORTANT` e sperimentazione per verificarne l'efficacia.

Una buona pratica è mantenere il file essenziale e rimandare ai documenti di dettaglio. La slide cita Claude Code, Codex e OpenCode; le modalità di caricamento delle istruzioni dipendono dallo strumento e dalla configurazione. Le istruzioni non sostituiscono la revisione umana.

### Progressive disclosure

La **progressive disclosure** consiste nel rendere disponibili le informazioni progressivamente, quando servono, invece di inserire ogni dettaglio nelle istruzioni iniziali. Per esempio, `AGENTS.md` può contenere le regole generali e rimandare a file dedicati agli standard frontend, alle convenzioni backend e ai requisiti del progetto.

In questo modo il coding agent parte da una guida leggibile e approfondisce i documenti pertinenti al compito, contenendo le informazioni caricate nel contesto. **Un link da solo non garantisce che un file venga letto**: le istruzioni devono specificare quando consultarlo, e gli obblighi espliciti di lettura vanno comunque rispettati.

Un esempio concreto è il repository UnderCover: il suo [`AGENTS.md`](AGENTS.md) rimanda ai documenti in `docs/` e richiede di leggere quelli di base prima di lavorare sul prodotto. Il coding agent che costruisce il progetto è distinto dall'UnderCover Agent che valuta i sinistri.

## MCP — Model Context Protocol

Il **Model Context Protocol (MCP)** è uno standard aperto per collegare applicazioni AI a strumenti e fonti di contesto esterni. La slide lo paragona a una **porta USB-C per le applicazioni AI**: un'interfaccia comune facilita il collegamento a integrazioni diverse, senza dover inventare ogni volta un protocollo di comunicazione.

In modo semplificato:

- Un **server MCP** espone capacità, per esempio uno strumento per interrogare un database o leggere una pagina web.
- Un'**applicazione compatibile**, tramite un client MCP, scopre e usa le capacità del server.
- Il modello può proporre una chiamata a uno strumento; l'applicazione la gestisce e restituisce il risultato al modello.

MCP può quindi servire sia a **usare strumenti messi a disposizione da altri**, sia a **condividere i propri strumenti** con applicazioni compatibili. Oltre ai tool, il protocollo prevede anche altri tipi di informazioni, come risorse e prompt.

La slide lo descrive come «creare un'API senza aver bisogno di un'API»: è un'analogia, non significa che il codice o le integrazioni spariscano. Un server MCP espone comunque un'interfaccia e può usare API esistenti per comunicare con i sistemi sottostanti.

La slide cita Claude Code, Codex e OpenCode tra le applicazioni che supportano MCP; funzionalità e configurazione variano. La compatibilità non garantisce sicurezza: occorre valutare l'affidabilità dei server, le credenziali e i permessi concessi agli strumenti.

### Esempio: collegare Playwright MCP

**Playwright** è uno strumento per automatizzare browser e testare applicazioni web: può aprire pagine, cliccare pulsanti, compilare moduli e verificare che l'interfaccia si comporti come previsto. È utile per i test *end-to-end*, che controllano un flusso dal punto di vista dell'utente, ad esempio aprire una pagina e inviare un modulo.

Il server **Playwright MCP** espone alcune capacità di interazione con il browser a un agente compatibile con MCP. Non coincide con la suite di test del progetto: l'agente può usarlo per esplorare e verificare l'interfaccia, mentre i test Playwright scritti nel codice possono essere rieseguiti automaticamente.

La slide mostra la configurazione con Claude Code:

```sh
claude mcp add playwright -- npx -y @playwright/mcp@latest
claude mcp list
```

Senza uno scope esplicito, la configurazione è locale all'utente **per il progetto corrente**. Con `-s project` si sceglie invece una configurazione di progetto condivisibile nel repository; `/mcp` nella sessione permette di controllare i server e gestire l'autenticazione di quelli remoti.

Per **OpenCode V2**, l'equivalente per il progetto corrente è:

```sh
opencode mcp add playwright -- npx -y @playwright/mcp@latest
opencode mcp list
```

Con `--global`, inserito prima di `--`, la configurazione è disponibile nei progetti dell'utente. In OpenCode, `/mcps` mostra e gestisce le connessioni; per un server remoto che richiede OAuth si può selezionare il server e autenticarsi da lì. L'esempio Playwright è un server locale e non richiede di per sé quel flusso.

Questi comandi **modificano la configurazione**; `npx` può scaricare ed eseguire un pacchetto, quindi bisogna verificare la fonte prima dell'uso. Il supporto e le opzioni possono cambiare: riferimento [documentazione MCP di OpenCode](https://opencode.ai/docs/mcp-servers).

### Skill

Una **skill** è un pacchetto riutilizzabile di istruzioni e, talvolta, file o script che aiuta un agente a svolgere un tipo specifico di compito, per esempio preparare una pull request secondo le convenzioni del progetto. L'agente può caricarne i dettagli quando sono pertinenti, applicando la *progressive disclosure*. A differenza di MCP, che standardizza il collegamento a capacità e dati esterni, una skill descrive principalmente **come affrontare un compito**; può comunque indicare all'agente di usare strumenti, anche MCP. Formato e modalità di attivazione dipendono dall'applicazione.

## I due significati di ADLC

Nel corso la sigla **ADLC** viene usata in due accezioni diverse. Per distinguerle, la slide le numera:

1. **Costruire agenti con il codice** (*Agent Development Lifecycle*): il ciclo di vita di un agente AI, dalla progettazione alla realizzazione e alla manutenzione. Comprende valutazioni, rischi e controlli, osservabilità e adozione. È il tema della maggior parte del corso.
2. **Costruire codice con gli agenti** (*AI-Driven Development Life Cycle*): il processo di sviluppo software assistito da coding agent, come Claude Code o OpenCode. La persona definisce obiettivi e vincoli, rivede piani e modifiche e resta responsabile del risultato.

**Esempio con UnderCover:** progettare e sviluppare l'agente che valuta i sinistri appartiene al primo significato; usare un coding agent per scrivere e verificare il codice della piattaforma appartiene al secondo. Le due attività possono quindi svolgersi insieme, ma non sono la stessa cosa.

### Agentic Development Lifecycle: le tre H

Questa slide approfondisce il **secondo significato**, cioè lo sviluppo di software con coding agent. Il corso organizza il processo in tre dimensioni:

| Dimensione | Principio | Cosa comprende |
| --- | --- | --- |
| **Platform** | **Harness** — l'agente e ciò che lo supporta | Stato e memoria, skill e integrazioni, eventuali sub-agenti e team di agenti. |
| **Process** | **Harden** — rendere più robusto l'ambiente di lavoro | Hook, linter e CI/CD; sandbox e gateway; test e valutazioni. |
| **People** | **Humans** — le persone | Responsabilità chiaramente assegnata, revisione sostanziale e controllo del processo dall'inizio alla fine. |

In pratica, non basta scegliere un agente capace: servono anche un **ambiente con controlli verificabili** e persone che comprendano, revisionino e si assumano la responsabilità del risultato. L'automazione aiuta, ma non elimina il giudizio umano.

**Harden in pratica:** formattazione, analisi statica e controllo dei tipi individuano problemi nel codice; test unitari ed end-to-end verificano comportamenti a livelli diversi; gli hook Git automatizzano alcuni controlli prima di un commit. Questi strumenti si completano, ma non sostituiscono una revisione significativa né dimostrano da soli che il software soddisfi i bisogni del cliente. Un esempio concreto è negli [appunti UnderCover](APPUNTI_UNDERCOVER.md#controlli-di-qualità-del-repository).

## Buone pratiche con i coding agent

La slide propone alcune abitudini per mantenere il controllo del lavoro affidato a un agente:

1. **Gestire il contesto:** usare una nuova sessione per un nuovo compito e, se supportato, compattare la conversazione prima che diventi troppo lunga. La compattazione riassume informazioni e può perdere dettagli: conserva decisioni e vincoli importanti nei file del progetto. Il comando `/compact` dipende dallo strumento.
2. **Pianificare prima:** per lavori articolati, chiedere un piano e rivederlo prima che l'agente scriva codice.
3. **Lavorare per fasi verificabili:** definire criteri di successo e controllarli prima di passare alla fase successiva, per esempio con test o verifiche dell'interfaccia.
4. **Creare checkpoint:** fare commit frequenti e coerenti, dopo le verifiche, per avere punti di riferimento. La slide cita anche `/rewind` e Git per tornare indietro: disponibilità e comportamento dipendono dallo strumento. Prima di annullare modifiche, verificare cosa verrebbe perso e non scartare lavoro altrui senza autorizzazione.
5. **Chiedere alternative:** quando esistono scelte progettuali significative, chiedere due o tre approcci con relativi vantaggi e compromessi prima di sceglierne uno.
6. **Conservare gli appunti:** mantenere nel repository un file di stato o avanzamento per trasferire alle sessioni successive risultati, decisioni e prossimi passi.

L'obiettivo non è seguire una procedura rigida per ogni piccola modifica, ma rendere il lavoro **comprensibile, verificabile e recuperabile**, mantenendo la responsabilità delle decisioni in mano alla persona.

## Risorse utili

### [Artificial Analysis](https://artificialanalysis.ai/)

Sito di analisi indipendente utile per **confrontare modelli AI e fornitori** e scegliere un compromesso adatto al proprio caso d'uso. Offre classifiche e valutazioni (*benchmark*) che permettono di confrontare, tra le altre cose:

- **Capacità:** risultati su diversi compiti, inclusi ragionamento, coding e uso di strumenti.
- **Costi:** prezzi e stime del costo per attività.
- **Velocità:** tempi di esecuzione e prestazioni dei fornitori.
- **Altre modalità:** modelli per immagini, video e voce, oltre ai modelli linguistici.

Per esempio, se devi scegliere un modello per un'applicazione, puoi confrontare qualità, costo e velocità di alcune alternative. Le classifiche sono un punto di partenza, non una garanzia: controlla la metodologia e prova i modelli sui dati e sui compiti reali della tua applicazione.

### [METR — Model Evaluation & Threat Research](https://metr.org/)

METR è un'organizzazione non profit che studia le **capacità e i rischi dei sistemi AI avanzati**, in particolare degli agenti autonomi. Pubblica ricerche, valutazioni e strumenti per comprendere cosa questi sistemi riescono a fare e quali rischi possono presentare.

Una risorsa è [Task-Completion Time Horizons](https://metr.org/time-horizons/), che studia la capacità degli agenti di completare autonomamente compiti di diversa durata. La durata si riferisce al tempo necessario a un essere umano per svolgere il compito, non necessariamente al tempo impiegato dall'agente. I risultati vanno interpretati rispetto ai compiti, alle condizioni e all'harness usati nella valutazione: non implicano che un agente riesca a svolgere qualsiasi lavoro reale di quella durata.

In sintesi, Artificial Analysis è utile soprattutto per confrontare modelli e fornitori; METR approfondisce anche la **valutazione delle capacità autonome e dei rischi** degli agenti.

## Domande e approfondimenti

_Spazio per aggiungere nuove domande e risposte durante il corso._
