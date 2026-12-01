# UnderCover — Appunti sul progetto del corso

Questo file raccoglie progressivamente contesto, concetti, decisioni e domande sul progetto pratico del corso **AI FDE**. È separato dagli [appunti teorici](APPUNTI_AI_FDE.md); i requisiti ufficiali del progetto rimangono nei documenti in `docs/`.

## Il progetto e il nostro ruolo

**UnderCover Travel Insurance** è una compagnia assicurativa di viaggi immaginaria. Il progetto accompagna il corso come *milestone project*: la soluzione cresce gradualmente, dalla prima versione funzionante fino a funzionalità più avanzate e alla messa in produzione.

Interpretiamo il ruolo di **Forward Deployed Engineer (FDE)** e architetto di soluzioni AI: lavoriamo a partire dalle esigenze del cliente, progettiamo una soluzione, la realizziamo e ne verifichiamo i risultati. Non basta collegare un LLM: occorre integrare dati, strumenti, interfacce, controlli e persone nel processo.

## Il problema

UnderCover vende tre piani assicurativi: **Economy, Premium e First**. Oggi tre addetti alla gestione dei sinistri (*claims handlers*) esaminano manualmente una coda di richieste. Per ciascun sinistro leggono la descrizione e i documenti del cliente e li confrontano con la polizza e le relative condizioni.

L'obiettivo è costruire una piattaforma con un agente AI, l'**UnderCover Agent**, che aiuti a gestire la coda con accuratezza paragonabile a quella degli addetti, mantenendo la supervisione umana dove richiesta.

### Che cos'è un sinistro?

Un **sinistro** (*claim*) è una richiesta presentata dall'assicurato affinché la compagnia valuti un evento coperto dalla polizza e, se previsto, paghi un indennizzo. Per esempio, un viaggiatore potrebbe chiedere il rimborso di spese sostenute in seguito a un imprevisto durante il viaggio.

## Il primo traguardo: il pilot

Secondo la specifica in [`docs/SPEC.md`](docs/SPEC.md), per ogni sinistro l'agente dovrà:

1. Leggere il sinistro, la polizza e la cronologia dei sinistri del cliente, oltre alle condizioni di polizza.
2. Decidere se **approvare**, **rifiutare** o **rinviare a un addetto** (*refer*), ad esempio quando servono ulteriori informazioni o una valutazione umana.
3. Calcolare l'importo da pagare in caso di approvazione.
4. Spiegare la decisione in due o tre frasi, indicando la sezione pertinente della polizza.

Gli addetti dovranno poter vedere la coda e lo stato dei sinistri, il dettaglio e le motivazioni delle decisioni, i passaggi dell'agente mentre lavora e le sue istruzioni in sola lettura.

### Come misuriamo il successo

La slide riassume il successo del pilot come la capacità di gestire i sinistri **straight through**, con accuratezza paragonabile a quella degli addetti e con un'autorizzazione umana per i pagamenti oltre 1.000 dollari.

Lo *straight-through rate* è la quota di sinistri che l'agente decide **senza rinviarli** a un addetto. Una decisione di approvazione in attesa di autorizzazione rientra in questa quota: l'autorizzazione al pagamento non è la stessa cosa del rinvio della decisione. Un tasso alto, però, non basta: bisogna verificare anche che decisioni e importi siano corretti.

La slide anticipa un primo esercizio nel notebook: sottoporre alcuni sinistri a degli LLM. È un passo esplorativo distinto dalla costruzione della piattaforma completa.

### Controlli importanti

- **Supervisione umana:** per importi superiori a **1.000 dollari**, l'agente può approvare il sinistro, ma il pagamento deve attendere l'autorizzazione di un addetto. Il sistema deve bloccare il pagamento prima dell'autorizzazione.
- **Decisioni verificabili:** l'agente deve seguire le condizioni della polizza e spiegare la propria decisione.
- **Valutazione separata:** le risposte degli addetti servono a verificare il lavoro dell'agente e non devono essere visibili all'agente stesso.
- **Limiti del pilot:** non sono previsti pagamenti reali, messaggi ai clienti o accesso con autenticazione; per decidere, l'agente usa le condizioni di polizza, non il manuale dei sinistri.

## Componenti previste

| Componente | Ruolo nel pilot |
| --- | --- |
| **Dashboard** | Interfaccia per gli addetti, realizzata con React, Vite e TypeScript. |
| **Backend** | Espone le API e gestisce dati e operazioni, usando FastAPI e SQLite. |
| **Agente** | Usa LangChain `create_agent` e accede ai sinistri e alle proprie istruzioni tramite le API del backend. |
| **Dati** | Contengono le informazioni aziendali iniziali; i dati di valutazione rimangono separati dall'agente. |
| **Test end-to-end** | Verificano i flussi dell'applicazione con Playwright. |

Questa è l'architettura **prevista per il pilot**, non una descrizione di funzionalità già completate. I dettagli sono in [`docs/TECH_STACK.md`](docs/TECH_STACK.md).

### Le tre parti di UnderCover

La slide evidenzia come dashboard e agente interagiscono entrambi con il backend tramite API:

```text
Dashboard  ── API ──▶  Backend  ◀── API ──  Agente
```

- **Dashboard — React, Vite e TypeScript:** mostra la coda dei sinistri, le attività dell'agente e le sue istruzioni in sola lettura.
- **Backend — FastAPI e SQLite:** gestisce dati iniziali (*seed*), coda, esecuzioni e decisioni, ed espone le operazioni tramite API descritte da un documento **OpenAPI**.
- **Agente — LangChain:** evolve l'esperimento del Day 2 in una componente del progetto. Ha un punto di ingresso per elaborare un sinistro e usa strumenti che chiamano le API del backend.

Il backend è quindi il punto di accesso condiviso ai dati e alle operazioni: l'agente raggiunge i sinistri e le proprie istruzioni tramite le sue API, non leggendo direttamente i file di valutazione. Requisiti e scelte tecniche sono rispettivamente in [`docs/SPEC.md`](docs/SPEC.md) e [`docs/TECH_STACK.md`](docs/TECH_STACK.md).

## Lab — Week 1, Day 2

Il notebook [`labs/week1day2.ipynb`](labs/week1day2.ipynb) introduce il problema dei sinistri attraverso esperimenti, prima della costruzione del pilot:

1. **Esaminare i dati:** 25 sinistri e le decisioni degli addetti, usate come riferimento per valutare le risposte.
2. **Provare alcuni modelli:** inviare i casi tramite OpenRouter e ottenere *output strutturati*, cioè risposte in un formato definito che rende più semplice confrontare decisione e importo.
3. **Esperimenti opzionali:** provare modelli più grandi, tra cui GPT-6 Sol con livello di ragionamento alto, e Jev di TypeSafe.
4. **Provare un agente LangChain:** usare strumenti per recuperare la polizza e registrare la decisione, confrontando questo approccio con le chiamate dirette ai modelli.

L'obiettivo è capire che un agente non è sempre necessario: per un flusso fisso, una singola chiamata può essere sufficiente e più semplice. Risultati, tempi e costi vanno misurati, perché possono variare tra modelli ed esecuzioni.

Nel lab le decisioni di riferimento servono alla **valutazione**, non devono essere inviate all'agente. Cinque casi richiedono il manuale dei sinistri, che il lab non mette a disposizione: ci si possono quindi aspettare errori su quei casi. Le chiamate API possono comportare costi; il notebook descrive quali parti sono opzionali.

### Riassunto del notebook

**Preparazione.** Il notebook legge `OPENROUTER_API_KEY` dal file `.env` e usa OpenRouter per chiamare i modelli. La versione principale usa modelli a pagamento; esiste anche [`labs/week1day2free.ipynb`](labs/week1day2free.ipynb). Impostando `TINY = True` si limita l'esperimento a cinque sinistri, utile per ridurre chiamate e costi.

**1. Esplorare i dati.** Si caricano la coda di 25 sinistri, le polizze, le condizioni di polizza e le decisioni di riferimento degli addetti. I casi sono classificati come *routine*, *hard* e *manual*: quelli manuali possono richiedere il manuale o la cronologia del cliente, informazioni non disponibili ai modelli in questo esperimento. Tabelle e grafici aiutano a capire la distribuzione dei casi prima di misurare i risultati.

**2. Chiamare direttamente gli LLM.** Per ogni sinistro, il *system prompt* contiene istruzioni e condizioni di polizza; lo *user prompt* contiene il sinistro e la polizza del cliente. Il modello restituisce una `ClaimDecision` strutturata con motivazione, decisione e importo. Il notebook confronta la risposta con quella dell'addetto e registra costo e tempo.

Una risposta è considerata corretta solo se **la decisione coincide e l'importo differisce al massimo di $1**. Non basta quindi approvare correttamente se poi si calcola un rimborso sbagliato. Il notebook esamina anche i casi errati e confronta le motivazioni, utili per capire *perché* il modello ha fallito.

**3. Provare opzioni aggiuntive.** Facoltativamente si può provare GPT-6 Sol e confrontare **Jev**, un modello decisionale che nel lab sceglie fra le tre opzioni e fornisce una confidenza, ma non genera la motivazione né calcola l'importo. Per questo viene valutato sulla **sola decisione**: il suo punteggio non è direttamente confrontabile con la metrica più severa che include il pagamento. Il notebook esplora anche l'idea di affidare i casi meno sicuri a un altro modello; una confidenza alta non garantisce comunque una risposta corretta.

**4. Usare un agente.** Con LangChain `create_agent`, il modello riceve due strumenti: `get_policy` per recuperare la polizza e `record_decision` per registrare la risposta. Nel notebook la registrazione avviene in un dizionario Python in memoria, non in un sistema di pagamento reale. Il ciclo richiede più interazioni con il modello rispetto alla chiamata diretta; poi i risultati vengono valutati con lo stesso criterio di decisione e importo.

**Esempio dei risultati salvati nel notebook** — non sono risultati ottenuti da una nostra esecuzione:

| Approccio | Corretti su 25 | Costo totale | Tempo medio per sinistro |
| --- | ---: | ---: | ---: |
| GPT-6 Luna, `low`, chiamata diretta | 17 | $0,0032 | 4,0 s |
| GPT-6 Luna, `medium`, chiamata diretta | 18 | $0,0061 | 3,5 s |
| GPT-6 Luna, `low`, agente | 18 | $0,0087 | 6,6 s |

In questa esecuzione l'agente ha ottenuto un caso corretto in più rispetto alla chiamata diretta `low`, ma è costato di più ed è stato più lento. **Un solo risultato su 25 casi non dimostra un miglioramento stabile**: prestazioni, costi e tempi possono variare. Occorre considerare anche il tipo di errore, non solo il punteggio aggregato.

**Sfida finale:** trovare il modello meno costoso che, usando l'agente, raggiunga **almeno 15 risultati corretti su 25 in modo consistente**. Per verificare la consistenza occorrono più prove; il sottoinsieme `TINY` è utile per iniziare ma non basta per valutare l'obiettivo sui 25 casi.

### API LLM e output strutturati

La slide presenta due funzionalità usate nel lab:

1. **Chat Completions API:** la richiesta include una lista Python di messaggi, ciascuno con un `role` e un `content`. Il messaggio `system` contiene le istruzioni generali; quello `user` contiene la richiesta specifica. La chiamata indica anche il modello da usare.
2. **Output strutturati:** invece di richiedere soltanto testo libero, si descrive il formato desiderato tramite uno schema. Nel lab lo schema è una classe Pydantic, passata come `response_format` a `parse()`.

La struttura mostrata nella slide è, in forma semplificata:

```python
from typing import Literal
from pydantic import BaseModel

class ClaimDecision(BaseModel):
    rationale: str
    decision: Literal["approve", "decline", "refer"]
    payout: float
```

La risposta attesa contiene quindi una **motivazione** (`rationale`), una **decisione** tra i tre valori consentiti e un **importo** (`payout`). Per esempio:

```json
{
  "rationale": "La richiesta rientra nelle condizioni della polizza.",
  "decision": "approve",
  "payout": 250.0
}
```

È solo un esempio illustrativo, non una decisione su un sinistro reale. Uno schema facilita l'interpretazione e la validazione del formato, ma **non garantisce che la decisione o l'importo siano corretti**. Supporto agli output strutturati, eventuali rifiuti ed errori dipendono dal modello e dal servizio usati.

### Confusion matrix: falsi positivi e falsi negativi

La **matrice di confusione** è una tabella che confronta le decisioni previste dal modello con quelle di riferimento, mostrando dove sono corrette e dove vengono confuse. Se, per esempio, definiamo *positivo* un sinistro che **dovrebbe essere approvato**, in una valutazione binaria:

| | Riferimento: da approvare | Riferimento: da non approvare |
| --- | --- | --- |
| **Modello: approva** | Vero positivo | **Falso positivo**: approvazione indebita |
| **Modello: non approva** | **Falso negativo**: mancata approvazione dovuta | Vero negativo |

I due errori possono avere conseguenze diverse: un falso positivo può causare un pagamento indebito, un falso negativo può danneggiare il cliente. Nel progetto le decisioni sono tre — `approve`, `decline` e `refer` — quindi una matrice completa distingue tutte e tre le classi: il rinvio non equivale necessariamente a un rifiuto. Inoltre, la matrice delle decisioni da sola non verifica se l'importo approvato sia corretto.

### Un agente con LangChain `create_agent`

La slide mostra come il lab costruisce un agente con **LangChain**, senza dover scrivere da zero tutto il ciclo di interazione tra modello e strumenti:

1. **Configurare il modello:** una classe come `ChatOpenAI` descrive il modello e l'indirizzo del servizio da chiamare, ad esempio OpenRouter.
2. **Definire gli strumenti:** il decoratore `@tool` rende una funzione disponibile come strumento. Nel lab, `get_policy` recupera la polizza e `record_decision` registra la decisione.
3. **Creare ed eseguire l'agente:** `create_agent` combina modello e strumenti; `invoke()` avvia l'elaborazione di una richiesta.

Schema illustrativo, non completo:

```python
llm = ChatOpenAI(model="openai/gpt-6-luna", base_url=...)

@tool
def get_policy(policy_id: str):
    ...

agent = create_agent(model=llm, tools=[get_policy, record_decision])
agent.invoke({"messages": [{"role": "user", "content": prompt}]})
```

`record_decision`, `prompt`, configurazione e import devono essere definiti a parte: per il codice completo si fa riferimento al notebook. Durante l'esecuzione, il modello può proporre una chiamata a uno strumento; il framework la gestisce, restituisce il risultato al modello e prosegue il ciclo.

Come nota la slide, sotto `create_agent` viene creato un **grafo LangGraph**, che coordina i passaggi dell'agente. Il corso approfondisce LangGraph nella seconda settimana.

## Roadmap del corso

La slide presenta l'evoluzione prevista di UnderCover nelle tre settimane. È una **roadmap formativa**, non l'elenco delle funzionalità già realizzate:

1. **Week 1 — Become an AI Engineer:** primi esperimenti sui sinistri con LLM in un notebook; costruzione del pilot con backend, dashboard e agente; modelli open source e *harness engineering*. La slide cita Claude Code come coding agent; nel nostro lavoro possiamo collaborare con l'agente di coding disponibile.
2. **Week 2 — Become an AI Architect:** valutazioni (*evals*) e osservabilità; RAG agentica e memoria; approvazione umana, gruppi di agenti e miglioramento dell'agente.
3. **Week 3 — Become an AI FDE:** sicurezza e guardrail, contesto aziendale e integrazioni; distribuzione su AWS AgentCore e passaggio della soluzione al cliente (*handover*).

Il corso propone anche la possibilità di seguire il progetto così com'è, migliorarlo o svilupparlo in una propria direzione. Per il lavoro corrente, i requisiti da realizzare restano quelli dei brief presenti in `docs/`: le funzionalità delle settimane successive non fanno parte automaticamente del pilot.

## Organizzazione del repository

La slide raggruppa il repository in **brief, prodotto, dati e lab, configurazione e controlli**. Questa è una mappa delle parti principali:

```text
undercover/
├── AGENTS.md              Istruzioni per il coding agent
├── docs/                  Requisiti e documenti di progetto
│   ├── SPEC.md            Esigenze del business e requisiti del pilot
│   ├── TECH_STACK.md      Tecnologie scelte
│   ├── CODE_STANDARDS.md  Convenzioni di codice
│   ├── PROCESS.md         Processo di pianificazione, sviluppo e verifica
│   ├── BRAND.md           Aspetto e tono dell'interfaccia
│   └── STATUS.md          Stato corrente del prodotto
├── backend/               API e logica backend
├── agent/                 Codice dell'UnderCover Agent
├── dashboard/             Interfaccia per gli addetti
├── e2e/                   Test end-to-end
├── data/                  Dati assicurativi e di valutazione
├── labs/                  Notebook e brief del corso
├── guides/                Guide e materiale di supporto
├── setup/                 Installazione e preparazione dell'ambiente
├── pyproject.toml         Dipendenze e configurazione Python
├── package.json           Dipendenze e script Node.js
└── lefthook.yml           Configurazione degli hook Git
```

**Come si usa:** `AGENTS.md` guida il coding agent verso i documenti del progetto; `docs/` descrive cosa costruire e come farlo. Le cartelle `backend/`, `agent/` e `dashboard/` ospitano il prodotto; `e2e/` contiene i test dei suoi flussi. Il pilot prevede FastAPI e SQLite per il backend, LangChain per l'agente, React/Vite/TypeScript per la dashboard e Playwright per i test end-to-end.

I dati in `data/` alimentano il lavoro sul progetto; quelli in `data/evals/` servono a valutare le decisioni e **non devono essere esposti all'agente**. I notebook in `labs/` sono esercizi separati dal prodotto; i brief delle giornate successive entrano nei requisiti quando vengono copiati in `docs/`.

`pyproject.toml` e `package.json` organizzano dipendenze e comandi; `lefthook.yml` configura controlli automatici associati agli hook Git, come quelli prima di un commit. Il piano del pilot, quando richiesto, va in `docs/PLAN.md`.

### Controlli di qualità del repository

La slide presenta i controlli previsti per verificare le modifiche al prodotto:

| Controllo | Strumenti | Scopo |
| --- | --- | --- |
| **Formattazione e linting** | Ruff per Python; Prettier ed ESLint per TypeScript | Uniformare il formato e individuare problemi o violazioni delle convenzioni. |
| **Controllo dei tipi** | Pyright per Python; `tsc` in modalità strict per TypeScript | Individuare incompatibilità tra tipi prima dell'esecuzione. |
| **Test unitari** | pytest e Vitest | Verificare singole parti del codice, con una soglia di copertura dell'80% per Python e TypeScript. |
| **Test end-to-end** | Playwright | Avviare backend e dashboard e verificare i flussi nel browser. |

Il comando `npm run check` esegue l'insieme dei controlli, inclusi i test end-to-end. L'hook **pre-commit**, gestito da Lefthook, esegue invece i controlli di formattazione, lint, tipi e test unitari applicabili ai file Python o TypeScript coinvolti nel commit; **non esegue Playwright**. Le istruzioni complete sono in [`docs/PROCESS.md`](docs/PROCESS.md).

La copertura indica quanta parte del codice viene esercitata dai test, non garantisce da sola che i test siano efficaci. Inoltre, questi controlli aiutano a proteggere la qualità del software, ma non sostituiscono la verifica delle decisioni assicurative dell'agente.

### Cosa controllano i linter

Un **linter** analizza il codice senza eseguirlo, segnalando potenziali errori, problemi di stile e strutture difficili da mantenere (*code smells*). La slide riassume le regole configurate per il repository:

**Ruff per Python**

- Regole di **pycodestyle** e **Pyflakes**: stile, nomi non definiti o non usati.
- **isort** e **pyupgrade**: ordine degli import e sintassi Python più moderna.
- **bugbear** e **simplify**: possibili bug e opportunità di semplificazione.
- **bandit**: alcuni problemi di sicurezza.
- Regole ispirate a **Pylint** e limiti di complessità: tra quelli indicati, massimo 5 argomenti e 12 rami, complessità 10 e 5 livelli di blocchi annidati.
- Regole per le convenzioni di **pytest** e **FastAPI**.

**ESLint per TypeScript**

- **typescript-eslint**: regole rigorose e stilistiche, anche basate sui tipi.
- **SonarJS**: possibili bug e code smells.
- **React Hooks** e **React Refresh**: regole specifiche per React.
- **jsx-a11y**: controlli di accessibilità nelle interfacce JSX.
- Regole per le convenzioni dei test **Vitest** e **Playwright**.
- Limiti indicati dalla slide: complessità 15, profondità 4, massimo 5 parametri e 200 righe per funzione.

I linter applicano solo le regole configurate e non individuano tutti i problemi: non sostituiscono test, valutazioni di sicurezza o revisione umana. Nell'hook pre-commit si applicano i controlli pertinenti ai file coinvolti; per l'insieme completo si usa `npm run check`.

## Stato iniziale

Al momento, [`docs/STATUS.md`](docs/STATUS.md) descrive uno scheletro «hello world»: un endpoint di salute del backend, un punto di ingresso dell'agente con uno strumento di verifica, una pagina della dashboard e un test end-to-end. **Le funzionalità assicurative non sono ancora implementate.**

Il lavoro sul pilot segue due passaggi: prima si prepara un piano da rivedere, poi, su richiesta, lo si implementa e verifica. In seguito il progetto evolverà durante il corso; ogni fase sarà guidata dai documenti e dai brief disponibili in `docs/`.

Per le istruzioni al coding agent e la progressive disclosure, vedi gli [appunti AI FDE](APPUNTI_AI_FDE.md#coding-agent-agentsmd-e-progressive-disclosure).

## Domande e approfondimenti

_Spazio per aggiungere domande, esempi e decisioni man mano che il progetto procede._
