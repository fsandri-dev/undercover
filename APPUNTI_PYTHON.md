# Appunti — Python

Raccolta progressiva di domande, spiegazioni ed esempi per imparare il linguaggio Python, anche a partire dal codice incontrato durante il corso.

## Domande e approfondimenti

### Funzioni, dizionari, f-string e JSON: `make_user_prompt`

Nel notebook [`labs/week1day2.ipynb`](labs/week1day2.ipynb) troviamo questa funzione completa:

```python
def make_user_prompt(claim):
    """The customer's policy record and the claim, as JSON."""
    policy = policies[claim["policy_id"]]
    return f"""# Policy record

{json.dumps(policy, indent=2)}

# Claim

{json.dumps(claim, indent=2)}
"""
```

La funzione riceve una richiesta di rimborso (*claim*), trova la polizza associata e restituisce un testo contenente entrambe. Il testo sarà usato come messaggio dell'utente per il modello.

#### Definizione della funzione

```python
def make_user_prompt(claim):
```

- `def` definisce una funzione, cioè un blocco di codice riutilizzabile.
- `make_user_prompt` è il suo nome.
- `claim` è il **parametro**: il nome con cui la funzione usa il valore ricevuto quando viene chiamata.
- I due punti introducono il corpo della funzione; le righe rientrate appartengono a quel corpo. In Python il **rientro** è significativo.

Per esempio, `make_user_prompt(claims[0])` passa alla funzione il primo elemento della lista `claims`: gli indici delle liste iniziano da zero.

#### Docstring

```python
"""The customer's policy record and the claim, as JSON."""
```

È una **docstring**, una stringa che documenta la funzione: «La polizza del cliente e la richiesta, in formato JSON». Non è il valore restituito. Le triple virgolette possono racchiudere anche testo su più righe.

#### Ricerca della polizza

```python
policy = policies[claim["policy_id"]]
```

Un **dizionario** associa chiavi a valori. Qui:

1. `claim["policy_id"]` legge dal dizionario `claim` il valore associato alla chiave `"policy_id"`, ad esempio `"POL-2001"`.
2. `policies["POL-2001"]` cerca nel dizionario `policies` la polizza associata a quell'identificativo.
3. `policy = ...` assegna la polizza trovata alla variabile locale `policy`.

Nel notebook `policies` è preparato in una cella precedente e indicizzato per identificativo. Se manca `"policy_id"` in `claim` o l'identificativo non è presente in `policies`, l'accesso con le parentesi quadre genera un `KeyError`.

#### `return`, f-string e JSON

```python
return f"""# Policy record

{json.dumps(policy, indent=2)}

# Claim

{json.dumps(claim, indent=2)}
"""
```

- `return` termina la funzione e **restituisce** il risultato a chi l'ha chiamata; non lo stampa automaticamente.
- `f` prima delle virgolette crea una **f-string**: le espressioni tra `{` e `}` sono valutate e inserite nel testo.
- Le triple virgolette consentono di scrivere la stringa su più righe, mantenendo gli a capo.
- `json.dumps(...)` converte un oggetto Python, come un dizionario, in una **stringa JSON**. Il modulo è disponibile grazie a `import json` eseguito prima nel notebook.
- `indent=2` formatta il JSON con un rientro di due spazi, rendendolo più leggibile.
- `# Policy record` e `# Claim` sono titoli Markdown **dentro la stringa**, non commenti Python.

#### Esempio semplificato

```python
import json

policies = {
    "POL-2001": {"policy_id": "POL-2001", "plan": "Premium"}
}
claim = {"claim_id": "CLM-1001", "policy_id": "POL-2001"}

prompt = make_user_prompt(claim)
print(prompt)
```

Il risultato stampato è:

```text
# Policy record

{
  "policy_id": "POL-2001",
  "plan": "Premium"
}

# Claim

{
  "claim_id": "CLM-1001",
  "policy_id": "POL-2001"
}
```

In sintesi, la funzione **prepara una stringa**: non chiama direttamente il modello. Nel notebook `make_messages` inserisce quella stringa nel contenuto di un messaggio con ruolo `user`; la chiamata al modello avviene successivamente.

### Pandas: `DataFrame` e `pivot_table`

Nel lab si può riassumere il risultato degli esperimenti così:

```python
scored = pd.DataFrame(luna_low + luna_medium)
scored.pivot_table(
    index=["model", "effort"],
    columns="difficulty",
    values="right",
    aggfunc="sum",
    sort=False,
)
```

`pd` è l'abbreviazione di `pandas`, importato nel notebook con `import pandas as pd`. Un **DataFrame** è una tabella con righe e colonne. `luna_low` e `luna_medium` sono liste di dizionari: l'operatore `+` unisce le due liste e `pd.DataFrame(...)` trasforma il risultato in una tabella, assegnata a `scored`. Ogni riga rappresenta il risultato di un esperimento su una richiesta.

#### Cosa fa `pivot_table`

Una **tabella pivot** raggruppa i dati e li riassume. Qui risponde alla domanda: «Per ogni modello e livello di effort, quante richieste ha indovinato a ciascun livello di difficoltà?»

- `index=["model", "effort"]`: raggruppa le **righe** per combinazione di modello e livello di effort. `effort` è il livello di ragionamento richiesto al modello.
- `columns="difficulty"`: crea una **colonna** per ogni livello di difficoltà presente, ad esempio `routine` e `hard`.
- `values="right"`: usa i valori della colonna `right`, che indica se il risultato è corretto (`True`) o no (`False`).
- `aggfunc="sum"`: quando più righe appartengono allo stesso gruppo, ne somma i valori `right`. Per questi booleani `True` vale 1 e `False` vale 0, quindi la somma conta i risultati corretti.
- `sort=False`: non richiede l'ordinamento automatico delle chiavi di raggruppamento; l'ordine può seguire quello dei dati incontrati.

#### Esempio

Immaginiamo che `scored` contenga:

| model | effort | difficulty | right |
| --- | --- | --- | --- |
| Luna | low | routine | True |
| Luna | low | routine | False |
| Luna | low | hard | True |
| Luna | medium | routine | True |
| Luna | medium | hard | False |

La tabella pivot sarà:

| model | effort | routine | hard |
| --- | --- | ---: | ---: |
| Luna | low | 1 | 1 |
| Luna | medium | 1 | 0 |

Per esempio, la cella `Luna / low / routine` vale **1** perché somma `True + False`, cioè `1 + 0`. Il valore non indica quante richieste sono state tentate né la percentuale di correttezza: indica **quante sono corrette**. Se una combinazione non compare nei dati, la cella può essere `NaN`, che indica un valore mancante, non necessariamente zero.

La chiamata a `pivot_table` restituisce un nuovo DataFrame: nell'esempio non viene assegnato a una variabile, ma Jupyter lo visualizza perché è l'ultima espressione della cella. `scored` resta la tabella originale.

### Annotazioni di tipo e `Literal`: `record_decision`

Nel notebook la funzione è preceduta da `@tool` e inizia così:

```python
@tool
def record_decision(
    claim_id: str,
    decision: Literal["approve", "decline", "refer"],
    payout: float,
    rationale: str,
) -> str:
```

È la **firma** della funzione: ne dichiara il nome, i parametri e il tipo di risultato previsto. Le annotazioni dopo i due punti sono **suggerimenti di tipo** (*type hints*), non valori assegnati:

- `claim_id: str`: identificativo della richiesta, previsto come stringa, ad esempio `"CLM-1001"`.
- `decision: Literal["approve", "decline", "refer"]`: decisione prevista come uno dei tre valori letterali indicati: approvare, rifiutare o rinviare a un collega. `Literal` è importato con `from typing import Literal`.
- `payout: float`: importo da pagare, previsto come numero decimale, ad esempio `420.0`.
- `rationale: str`: motivazione della decisione, prevista come stringa.
- `-> str`: indica che la funzione dovrebbe **restituire** una stringa. La freccia è un'annotazione, non l'istruzione che restituisce il valore: quella è `return`.

Di per sé, Python non applica automaticamente queste annotazioni come controlli durante una normale chiamata. Possono però essere usate da editor, strumenti di analisi e librerie per documentare o validare i dati. Nel notebook `@tool` è un **decoratore** di LangChain: trasforma la funzione in uno strumento utilizzabile dall'agente, usando anche le annotazioni e la docstring per descriverne gli input.

Il corpo della funzione nel notebook salva la decisione nel dizionario `recorded` e restituisce una conferma:

```python
recorded[claim_id] = {
    "decision": decision,
    "payout": payout,
    "rationale": rationale,
}
return f"Recorded {decision} on {claim_id}"
```

Per esempio, se lo strumento viene invocato con `claim_id="CLM-1001"`, `decision="approve"`, `payout=420.0` e `rationale="The claim is covered."`, registra quei valori in `recorded` e restituisce la stringa `"Recorded approve on CLM-1001"`. Nel lab il dizionario è in memoria: questo esempio non salva la decisione in un database.
