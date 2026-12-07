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

- PR #10 in bozza nel monorepo. Verificati il backtest da CSV, la parità con soglia zero e il primo record paper su Kraken.
- Sul campione esplorativo BTC/USD (216 candele di test a 15 minuti), rendimento netto −2,304% senza filtro e −4,772% con soglia 0,80. Un singolo intervallo non valida la strategia.
- Registrati progetto, fonte, servizio, architettura, indice e log nel second brain.

## Per riprendere

1. Confrontare la cartella locale e la PR #10 tramite worktree separato. Conservare file locali, modifiche non committate e segreti.
2. Integrare le differenze compatibili, eseguire lint, test e prova CLI. Registrare eventuali collisioni prima del merge.
3. Per la validazione estesa vedere la [roadmap](concepts/roadmap.md).

## Collegamenti

[Panoramica](overview.md) · [Decisioni](concepts/decisions.md) · [Roadmap](concepts/roadmap.md) · [Cronologia](history/timeline.md)
