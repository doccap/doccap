---
title: Come funziona questa wiki
type: schema
status: attivo
updated: 2026-12-07
sources: []
---

# Wiki di Finance Bot — istruzioni (lo «schema»)

> **Unica fonte di verità del progetto** dal primo giorno (2026-12-07). Memoria permanente scritta e tenuta in ordine
> dagli agenti (Claude Code, Codex, ChatGPT o altri), letta dal proprietario. Segue il modello «LLM Wiki» di Andrej
> Karpathy (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) e lo standard di avvio progetto del
> second brain di Antonio.

## 1. L'idea in tre righe

Invece di ricostruire ogni volta il progetto leggendo codice, commit e documenti sparsi, un agente **compila una
volta** ciò che sa in pagine collegate e le **tiene aggiornate**. Il proprietario cura le fonti e fa domande;
l'agente fa tutto il resto (riassunti, collegamenti, coerenza).

## 2. I livelli

| Livello | Dove | Chi lo scrive | Regola |
|---|---|---|---|
| **Fonti grezze** | [`sources/`](sources/README.md) | il proprietario (o l'agente su sua richiesta) | **Immutabili**: si aggiungono, non si modificano |
| **Codice e storia** | il codice, `git log` | gli agenti mentre lavorano | Descrivono il comportamento esatto; la wiki li spiega |
| **Pagine della wiki** | tutto il resto di `wiki/` | **solo gli agenti** | Sintesi collegate, sempre con le fonti citate |
| **Schema** | questo file | proprietario e agenti insieme | Si evolve quando si scopre un modo migliore |

## 3. Come la legge un agente

1. [index.md](index.md): il catalogo di tutte le pagine. Per una visione d'insieme: [overview.md](overview.md).
2. Lo stato di oggi e cosa fare per primo: [status.md](status.md).
3. Cosa è successo di recente: `grep "^## \[" wiki/log.md | tail -10`.
4. Prima di toccare codice, servizi o produzione: [vincoli](concepts/constraints.md) e [insidie](tech/pitfalls.md).

## 4. Le tre operazioni

### 4.1 Ingest (aggiungere conoscenza)
1. Se la fonte è esterna o fragile (testo incollato, vocale trascritto, messaggio, documento), salvala prima in
   `sources/` come `AAAA-MM-GG-titolo-breve.md` ([sources/README.md](sources/README.md)). Le sessioni di lavoro non
   ne hanno bisogno: la loro fonte è il `git log`.
2. Individua fatti nuovi, decisioni, insidie, richieste, contraddizioni con la wiki.
3. Aggiorna **tutte** le pagine toccate e la [cronologia](history/timeline.md). Pagina nuova solo se l'argomento
   ricorre o merita un nome proprio.
4. Se qualcosa contraddice una pagina, correggila e scrivi nella sua sezione «Storia» cosa è cambiato e quando.
5. Aggiorna [index.md](index.md) e aggiungi una voce in fondo a [log.md](log.md): `## [AAAA-MM-GG] ingest | titolo`.
6. Lancia il controllo (§4.3).

**A fine di ogni sessione l'ingest è obbligatorio:** si riscrive [status.md](status.md) (con «Per riprendere»), si
aggiungono decisioni, insidie e cronologia, si aggiornano le pagine toccate, poi controllo, test e commit.

**`status.md` resta corto (sotto ~8 KB)** perché si carica all'avvio di ogni sessione: un solo handoff, l'ultimo; il
precedente si sposta in cima a `history/handoffs.md`. Vincoli, insidie e indice non si caricano con `@`.

### 4.2 Query (fare domande)
Parti da `index.md`, rispondi **citando le pagine**. Se la risposta vale oltre la conversazione, salvala in
[`questions/`](questions/README.md), collegala, aggiorna indice e log.

### 4.3 Lint (controllo di salute)
```bash
python3 -m scripts.wiki_lint          # errori: link rotti, frontmatter, pagine fuori indice, segreti, log
python3 -m scripts.wiki_lint --all    # anche avvisi: pagine orfane, pagine non aggiornate da 30 giorni
```
Il test `tests/test_wiki.py` fa fallire `pytest` se ci sono errori. Periodicamente un agente rilegge la wiki cercando
contraddizioni, affermazioni superate, collegamenti mancanti, domande da proporre al proprietario.

## 5. Chi ha ragione se due fonti non coincidono

1. **La wiki** per regole, decisioni, stato, storia e direzione futura.
2. **Il codice** (e i dati di produzione) per come funzionano davvero le cose oggi.
3. Le [fonti](sources/README.md) sono copie storiche: non vincono mai sulle pagine.

## 6. Completezza

Chi legge solo `wiki/` deve capire **tutto** del progetto: ogni decisione in [decisioni](concepts/decisions.md), ogni
insidia in [insidie](tech/pitfalls.md), ogni fatto datato in [cronologia](history/timeline.md), moduli, dati, script e
variabili in [architettura](tech/architecture.md) e [operazioni](tech/operations.md), ogni idea futura in
[roadmap](concepts/roadmap.md). Quando servono: `features/` (una pagina per funzione), `services/` (una pagina per
servizio esterno), `people/` (proprietario, utenti), `feedback/`. Fuori dalla wiki solo il codice e le porte
d'ingresso (`AGENTS.md`, `CLAUDE.md`, `README.md`).

## 7. Convenzioni delle pagine

- **Nomi** di cartelle e file in inglese, minuscoli, con trattini; **testo** in italiano.
- **Frontmatter obbligatorio** (chiavi in inglese):
  ```yaml
  ---
  title: Titolo della pagina
  type: concetto        # schema | indice | log | panoramica | stato | persona | servizio | funzione | concetto | storia | domanda | fonte
  status: attivo        # attivo | proposta | dismesso | storico
  updated: AAAA-MM-GG
  sources: [sources/AAAA-MM-GG-titolo.md]
  ---
  ```
- **Struttura:** titolo `#`, una riga di sintesi in citazione (`> …`), il corpo, poi «Collegamenti» e, se serve,
  «Storia» (date assolute, la più recente in fondo).
- **Collegamenti relativi** in Markdown standard, non `[[wikilink]]`. **Date sempre assolute.** Pagine corte e dense.

## 8. Cosa non va mai nella wiki

- **Segreti** (chiavi, token, password, URL di database con credenziali): solo `.env` e il servizio di hosting.
- Dati personali oltre lo stretto necessario.

## 9. Mappa delle cartelle

```
wiki/
├── README.md      questo file (schema)
├── index.md       catalogo delle pagine
├── log.md         registro cronologico, solo in aggiunta
├── overview.md    il progetto in una pagina
├── status.md      stato attuale e prossimi passi (si riscrive a ogni sessione)
├── glossary.md    parole del progetto
├── sources/       fonti grezze immutabili (la prima è l'idea iniziale)
├── concepts/      vincoli, decisioni, roadmap
├── tech/          architettura, operazioni, insidie
├── history/       cronologia e incidenti
├── questions/     risposte salvate dalle query
└── (quando servono) features/, services/, people/, feedback/
```

## Collegamenti

[Indice](index.md) · [Stato](status.md) · [Panoramica](overview.md)
