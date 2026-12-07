---
title: Stato attuale
type: stato
status: attivo
updated: 2026-12-07
sources: []
---

# Stato attuale

> Fotografia al **2026-12-07**. Va riscritta a ogni sessione (ingest).

## In sintesi

- PR #10 verificata nel worktree `/private/tmp/finance-bot-pr10`, branch `integrate/finance-bot-pr10`, dalla testa `f429ec9`.
- Riconciliazione conclusa: Antonio ha confermato che `/Users/doccap/doccap/finance/bot` era solo una cartella segnaposto, senza lavoro locale. Nessun file da integrare o conflitto da risolvere. Checkout originale su `main` e modifiche estranee intatti.
- Passati 8 test e lint wiki. Backtest sintetico: capitale 250, costo 15 bps per lato, saldo 290,17 senza filtro e 284,65 con soglia 0,80; soglia zero: entrambi 290,17 e posizioni identiche a ogni passo. Non è una validazione di redditività.
- Paper pubblico Kraken terminato dopo un record con `--once`, senza ordini. Comandi, hash del CSV e risultati nelle [operazioni](tech/operations.md).
- Setup Second Brain riusato. Scheda Notion esistente aggiornata; memoria preesistente trovata su `origin/master` del Second Brain, assente nel checkout locale arretrato.

## Per riprendere

1. Obiettivo di Antonio: trading con denaro reale. Budget iniziale 5 EUR, rilevazioni a 7/14/21/30 giorni; eventuali aumenti 50/500 EUR da riesaminare, mai automatici. Candidato Kraken BTC/EUR; da confermare conto, limite di perdita e macchina sempre accesa. La CLI corrente simula soltanto.
2. PR #10 pronta per la revisione di Antonio; merge riservato a lui.
3. Per la validazione estesa vedere la [roadmap](concepts/roadmap.md).

## Collegamenti

[Panoramica](overview.md) · [Decisioni](concepts/decisions.md) · [Roadmap](concepts/roadmap.md) · [Cronologia](history/timeline.md) · [Handoff precedenti](history/handoffs.md)
