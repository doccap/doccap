---
title: Roadmap
type: concetto
status: proposta
updated: 2026-12-07
sources: []
---

# Roadmap

> Fasi, idee e direzione futura. Nulla si implementa prima del via del proprietario.

## Fasi

1. Completato sul branch: CLI, confronto cronologico e avvio paper.
2. Completato: Antonio conferma che la cartella locale era un segnaposto senza codice.
3. Da verificare: stabilità del risultato su periodi distinti e costi diversi.

## Obiettivo confermato da Antonio

Arrivare al trading con denaro reale. Il prototipo attuale rimane esclusivamente un simulatore.

Prima di implementare l'esecuzione reale: definire exchange, coppia, capitale massimo e limite di perdita con Antonio. Poi progettare autenticazione senza prelievi, gestione ordini e duplicati, limiti di esposizione, arresto, riconciliazione di saldi/ordini e recupero dopo interruzioni. Verificare tali controlli in un ambiente di prova prima di abilitare ordini reali. I test del simulatore non dimostrano redditività. Nessuna autorizzazione a piazzare ordini è stata data.

## Collegamenti

[Decisioni](decisions.md) · [Stato](../status.md)

## Prova proposta da Antonio

Capitale iniziale massimo 5 EUR. Rilevazioni a 7, 14, 21 e 30 giorni dall'avvio reale: valore totale in EUR, rendimento cumulato e del periodo, commissioni, numero di operazioni e massimo drawdown. Valorizzare anche le posizioni aperte e distinguere il costo stimato di liquidazione. Confronti simulati paralleli: strategia senza filtro e acquisto/mantenimento della stessa coppia.

Antonio propone aumenti successivi a 50 EUR e poi 500 EUR se il risultato è convincente. Sono ipotesi condizionate, non autorizzazioni ad aumentare automaticamente il capitale. Quattro rilevazioni cumulative positive non sono prove indipendenti né dimostrano redditività stabile. Nessun aumento senza riesame e decisione esplicita.

Candidato tecnico: Kraken spot BTC/EUR, da confermare dopo controllo API dei minimi e delle commissioni del conto. Il simulatore usa oggi 15 bps per lato: questo valore non va riutilizzato come costo reale senza verifica. Fonti: [minimi](https://support.kraken.com/articles/360001389303-overview-of-cryptocurrency-minimums), [commissioni](https://www.kraken.com/pro/fees). Il modello attuale è un HMM con emissioni fisse e transizioni stimate, non un sistema che si migliora autonomamente.
