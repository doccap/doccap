---
title: Operazioni
type: concetto
status: attivo
updated: 2026-12-07
sources: []
---

# Operazioni

> Come si installa, si avvia, si prova e si pubblica.

## Avvio in locale

Da `finance/bot`, ambiente verificato con Python 3.12 e dipendenze fissate:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
mkdir -p output
.venv/bin/python -m scripts.sample_prices > output/sample.csv
.venv/bin/python regime_bot.py backtest output/sample.csv --threshold 0.8
.venv/bin/python regime_bot.py backtest output/sample.csv --threshold 0
.venv/bin/python regime_bot.py paper --pair XBTUSD --interval 15 --once
.venv/bin/python regime_bot.py paper --pair XBTUSD --interval 15
```

Il CSV deve contenere almeno 145 candele consecutive a intervallo fisso con intestazione `timestamp,open,close` e timestamp Unix in secondi. Il primo 70% serve a stimare le transizioni dell'HMM. Sul restante 30% due portafogli ricevono gli stessi segnali e prezzi. Solo il secondo applica la soglia agli ingressi. I segnali usano dati fino alla chiusura precedente. L'esecuzione simulata avviene all'apertura successiva, con liquidazione finale all'ultima chiusura.

Il modello a quattro stati usa il trend su cinque candele e il superamento del range delle venti chiusure precedenti, normalizzati per la volatilità recente. Le emissioni gaussiane sono ipotesi fisse. La probabilità filtrata misura la confidenza del modello sul regime. Un segnale rialzista (rialzo o breakout con trend positivo) permette di investire tutto il saldo spot. Un cambio a regime non rialzista chiude la posizione. Una perdita di confidenza da sola blocca nuovi ingressi e mantiene quelli esistenti.

I parametri di esempio sono 250 unità della valuta di quotazione, soglia 0,80 e costo complessivo ipotizzato di 15 punti base per lato. Sono modificabili con `--capital`, `--threshold` e `--cost-bps`. Il drawdown è misurato sui prezzi osservati. Gli scarti contano le singole candele con segnale di ingresso respinto mentre il portafoglio è liquido.

La modalità paper legge il feed pubblico Kraken senza credenziali. Allena le transizioni sullo storico di candele chiuse disponibile all'avvio e usa il prezzo osservato della candela corrente per simulare l'esecuzione. Stampa un record JSON per candela, redirezionabile su file. Ctrl+C termina la sessione. Ogni avvio riparte dal capitale iniziale. Il programma non trasmette ordini.


## Controlli

```bash
.venv/bin/python -m scripts.wiki_lint --all
.venv/bin/python -m pytest -q
```

## Verifica riproducibile del 2026-12-07

`scripts.sample_prices` genera 600 candele sintetiche a 15 minuti (420 training, 180 test), senza rete né dati personali.
SHA-256 del CSV: `9d259af57c7fd882300519ccc3de8be696d7aefcf91e07f55d3cf1efe822257f`.
Con Python 3.12.13, NumPy 2.3.5 e pytest 9.0.2: 8 test passati. Capitale 250 e costi 15 bps per lato:

| Threshold | Portfolio | Equity | Return (%) | Entries | Skipped |
|---|---|---|---|---|---|
| 0.80 | senza_filtro | 290.17 | 16.066 | 7 | 0 |
| 0.80 | con_filtro | 284.65 | 13.858 | 7 | 4 |
| 0 | entrambi | 290.17 | 16.066 | 7 | 0 |

I test verificano anche le posizioni non arrotondate a ogni passo a soglia zero, l'invarianza dei segnali se cambiano chiusure future, i costi di acquisto/vendita e l'esclusione della candela aperta dal feed e dal training paper.
Questo campione verifica il software, non la redditività. `paper --once` termina subito dopo il primo record; prova pubblica riuscita: candela chiusa `2026-12-07T09:45:00+00:00`, regime laterale, probabilità 0,9303, prezzo osservato 47945,9, saldo 250 e nessun ingresso. Il feed corrente non è riproducibile; il CSV sintetico sì.

## Collegamenti

[Architettura](architecture.md) · [Insidie](pitfalls.md)
