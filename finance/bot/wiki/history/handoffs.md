---
title: Handoff precedenti
type: storia
status: storico
updated: 2026-12-07
sources: []
---

# Handoff precedenti

## 2026-12-07 — prima del chiarimento di Antonio

## In sintesi

- PR #10 verificata nel worktree `/private/tmp/finance-bot-pr10`, branch `integrate/finance-bot-pr10`, dalla testa `f429ec9`.
- Integrazione locale ancora sospesa: `/Users/doccap/doccap/finance/bot` è vuota, nessun file locale da confrontare. Richiesto il percorso corretto. Checkout originale su `main` e modifiche estranee intatti.
- Passati 8 test e lint wiki. Backtest sintetico: capitale 250, costo 15 bps per lato, saldo 290,17 senza filtro e 284,65 con soglia 0,80; soglia zero: entrambi 290,17 e posizioni identiche a ogni passo. Non è una validazione di redditività.
- Paper pubblico Kraken terminato dopo un record con `--once`, senza ordini. Comandi, hash del CSV e risultati nelle [operazioni](../tech/operations.md).
- Setup Second Brain riusato. Scheda Notion esistente aggiornata; memoria preesistente trovata su `origin/master` del Second Brain, assente nel checkout locale arretrato.

## Per riprendere

1. Ottenere il percorso del codice locale non pushato: il percorso indicato è vuoto.
2. Confrontare e integrare nel worktree solo i file pertinenti, poi ripetere i controlli. Merge riservato ad Antonio.
3. Per la validazione estesa vedere la [roadmap](../concepts/roadmap.md).

## 2026-12-07 — prima della verifica locale

## In sintesi

- PR #10 in bozza nel monorepo. Verificati il backtest da CSV, la parità con soglia zero e il primo record paper su Kraken.
- Sul campione esplorativo BTC/USD (216 candele di test a 15 minuti), rendimento netto −2,304% senza filtro e −4,772% con soglia 0,80. Un singolo intervallo non valida la strategia.
- Registrati progetto, fonte, servizio, architettura, indice e log nel second brain.

## Per riprendere

1. Confrontare la cartella locale e la PR #10 tramite worktree separato. Conservare file locali, modifiche non committate e segreti.
2. Integrare le differenze compatibili, eseguire lint, test e prova CLI. Registrare eventuali collisioni prima del merge.
3. Per la validazione estesa vedere la [roadmap](../concepts/roadmap.md).


[Stato attuale](../status.md)
