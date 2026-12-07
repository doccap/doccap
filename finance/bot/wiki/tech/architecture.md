---
title: Architettura
type: concetto
status: proposta
updated: 2026-12-07
sources: []
---

# Architettura

> Come è costruito il progetto: componenti, flussi, dati, servizi esterni, configurazione.

## Vista d'insieme

Il comando backtest legge CSV a intervallo fisso. Il comando paper legge candele Kraken. Entrambi passano dal filtro HMM e dalla stessa contabilità spot.

## Componenti

| Componente | Tecnologia | Responsabilità |
|---|---|---|
| Modello | NumPy | Emissioni gaussiane fisse, transizioni stimate sul training e filtro causale |
| Portafoglio | Python | Saldo liquido o posizione lunga, costi per lato |

## Dati

Le righe contengono timestamp Unix in secondi, apertura e chiusura. Lo stato paper resta in memoria.

## Servizi esterni

Kraken Spot REST, endpoint pubblico OHLC, senza autenticazione.

## Configurazione

Variabili d'ambiente: solo i nomi, in `.env.example`.

## Collegamenti

[Operazioni](operations.md) · [Insidie](pitfalls.md)
