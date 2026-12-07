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

Da `finance/bot`, con Python 3.10 o successivo:

```sh
python -m pip install numpy
python regime_bot.py backtest prezzi.csv
python regime_bot.py paper --pair XBTUSD --interval 15
```

Il CSV deve contenere almeno 145 candele consecutive a intervallo fisso con intestazione `timestamp,open,close` e timestamp Unix in secondi. Il primo 70% serve a stimare le transizioni dell'HMM. Sul restante 30% due portafogli ricevono gli stessi segnali e prezzi. Solo il secondo applica la soglia agli ingressi. I segnali usano dati fino alla chiusura precedente. L'esecuzione simulata avviene all'apertura successiva, con liquidazione finale all'ultima chiusura.

Il modello a quattro stati usa il trend su cinque candele e il superamento del range delle venti chiusure precedenti, normalizzati per la volatilità recente. Le emissioni gaussiane sono ipotesi fisse. La probabilità filtrata misura la confidenza del modello sul regime. Un segnale rialzista (rialzo o breakout con trend positivo) permette di investire tutto il saldo spot. Un cambio a regime non rialzista chiude la posizione. Una perdita di confidenza da sola blocca nuovi ingressi e mantiene quelli esistenti.

I parametri di esempio sono 250 unità della valuta di quotazione, soglia 0,80 e costo complessivo ipotizzato di 15 punti base per lato. Sono modificabili con `--capital`, `--threshold` e `--cost-bps`. Il drawdown è misurato sui prezzi osservati. Gli scarti contano le singole candele con segnale di ingresso respinto mentre il portafoglio è liquido.

La modalità paper legge il feed pubblico Kraken senza credenziali. Allena le transizioni sullo storico di candele chiuse disponibile all'avvio e usa il prezzo osservato della candela corrente per simulare l'esecuzione. Stampa un record JSON per candela, redirezionabile su file. Ctrl+C termina la sessione. Ogni avvio riparte dal capitale iniziale. Il programma non trasmette ordini.


## Controlli

```bash
python3 -m scripts.wiki_lint
python3 -m pytest -q
```

## Collegamenti

[Architettura](architecture.md) · [Insidie](pitfalls.md)
