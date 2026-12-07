"""Simulatore spot long/cash. Richiede Python 3.10+ e NumPy."""
import argparse
import csv
import json
import math
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np


@dataclass(frozen=True)
class Bar:
    timestamp: int
    open: float
    close: float


WINDOW = 20
NAMES = ("rialzo", "ribasso", "laterale", "breakout")
# Prototipi nelle unità definite da features(): trend normalizzato e distanza dal range.
CENTERS = np.array([[1.2, 0], [-1.2, 0], [0, 0], [0, 1.5]])
WIDTHS = np.array([[0.8, 0.6], [0.8, 0.6], [0.5, 0.35], [2.4, 1.1]])


def validate(bars, step=None):
    if len(bars) < WINDOW + 2:
        raise ValueError("Serie troppo corta.")
    for i, bar in enumerate(bars):
        if not all(math.isfinite(x) and x > 0 for x in (bar.open, bar.close)):
            raise ValueError("Prezzo mancante o non positivo.")
        if i and bar.timestamp - bars[i - 1].timestamp != step:
            raise ValueError("Le candele devono essere regolari, ordinate e senza buchi.")
    if step <= 0:
        raise ValueError("Timestamp non crescenti.")


def features(bars):
    prices = np.log([b.close for b in bars])
    rows = []
    for i in range(WINDOW, len(prices)):
        prior = prices[i - WINDOW:i]
        sigma = max(np.std(np.diff(prior)), 1e-6)
        trend = (prices[i] - prices[i - 5]) / (sigma * math.sqrt(5))
        breach = max(prices[i] - max(prior), min(prior) - prices[i], 0) / sigma
        rows.append((trend, breach))
    return np.clip(rows, -10, 10)


def likelihoods(rows):
    residual = (rows[:, None, :] - CENTERS) / WIDTHS
    logs = -0.5 * (residual ** 2).sum(axis=2) - np.log(WIDTHS).sum(axis=1)
    return np.exp(logs - logs.max(axis=1, keepdims=True))


def advance(posterior, transition, observation):
    weights = (posterior @ transition) * observation
    return weights / weights.sum()


def fit(observations):
    # Baum-Welch sulle transizioni. Emissioni fissate per mantenere interpretabili gli stati.
    transition = np.eye(4) * 0.8 + 0.05
    for _ in range(15):
        forward = np.empty_like(observations)
        forward[0] = observations[0] / observations[0].sum()
        for i in range(1, len(forward)):
            forward[i] = advance(forward[i - 1], transition, observations[i])
        counts = np.full((4, 4), 0.5)
        backward = np.ones(4)
        for i in range(len(forward) - 1, 0, -1):
            evidence = observations[i] * backward
            joint = forward[i - 1, :, None] * transition * evidence
            counts += joint / joint.sum()
            backward = transition @ evidence
            backward /= backward.sum()
        transition = counts / counts.sum(axis=1, keepdims=True)
    p = observations[0] / observations[0].sum()
    for obs in observations[1:]:
        p = advance(p, transition, obs)
    return transition, p


class Account:
    def __init__(self, capital, cost):
        self.cash, self.units = capital, 0.0
        self.capital, self.peak, self.drawdown = capital, capital, 0.0
        self.cost, self.entries, self.skipped = cost, 0, 0

    def value(self, price):
        return self.cash + self.units * price

    def mark(self, price):
        equity = self.value(price)
        self.peak = max(self.peak, equity)
        self.drawdown = max(self.drawdown, 1 - equity / self.peak)

    def signal(self, p, trend, threshold, price):
        state = p.argmax()
        bullish = state == 0 or (state == 3 and trend > 0)
        if self.units and not bullish:
            self.sell(price)
        elif not self.units and bullish:
            if p[state] >= threshold:
                self.units = self.cash / (price * (1 + self.cost))
                self.cash = 0.0
                self.entries += 1
            else:
                self.skipped += 1
        self.mark(price)

    def sell(self, price):
        self.cash += self.units * price * (1 - self.cost)
        self.units = 0.0
        self.mark(price)

    def summary(self, price):
        return dict(equity=round(self.value(price), 2),
                    rendimento_pct=round(100 * (self.value(price) / self.capital - 1), 3),
                    drawdown_pct=round(100 * self.drawdown, 3),
                    ingressi=self.entries, segnali_ingresso_scartati=self.skipped)


def compare(bars, args):
    validate(bars, bars[1].timestamp - bars[0].timestamp if len(bars) >= 2 else None)
    split = int(len(bars) * 0.7)
    if split - WINDOW < 80 or len(bars) - split < 3:
        raise ValueError("Servono almeno 145 candele.")
    rows = features(bars)
    obs = likelihoods(rows)
    transition, p = fit(obs[:split - WINDOW])
    accounts = [Account(args.capital, args.cost_bps / 10000) for _ in range(2)]
    for i in range(split, len(bars)):
        # p e trend usano solo chiusure anteriori all'apertura i.
        for account, threshold in zip(accounts, (0, args.threshold)):
            account.signal(p, rows[i - WINDOW - 1, 0], threshold, bars[i].open)
            account.mark(bars[i].close)
        p = advance(p, transition, obs[i - WINDOW])
    for account in accounts:
        account.sell(bars[-1].close)
    return {name: account.summary(bars[-1].close)
            for name, account in zip(("senza_filtro", "con_filtro"), accounts)}


def snapshot(pair, interval):
    query = urlencode(dict(pair=pair, interval=interval))
    with urlopen("https://api.kraken.com/0/public/OHLC?" + query, timeout=15) as response:
        payload = json.load(response)
    if payload["error"]:
        raise ValueError(", ".join(payload["error"]))
    data = next(rows for key, rows in payload["result"].items() if key != "last")
    bars = [Bar(int(r[0]), float(r[1]), float(r[4])) for r in data]
    validate(bars, interval * 60)
    return bars[:-1], bars[-1]


def paper(args):
    bars, current = snapshot(args.pair, args.interval)
    if len(bars) < 120:
        raise ValueError("Storico insufficiente per inizializzare il modello.")
    rows = features(bars)
    transition, p = fit(likelihoods(rows))
    account = Account(args.capital, args.cost_bps / 10000)
    last = bars[-1].timestamp
    while True:
        account.signal(p, rows[-1, 0], args.threshold, current.close)
        print(json.dumps(dict(candela_utc=datetime.fromtimestamp(last, timezone.utc).isoformat(),
                              regime=NAMES[p.argmax()], probabilita=round(float(p.max()), 4),
                              prezzo_simulato=current.close, **account.summary(current.close))), flush=True)
        if args.once:
            return
        while True:
            time.sleep(args.poll)
            try:
                bars, current = snapshot(args.pair, args.interval)
            except (URLError, TimeoutError) as error:
                print(f"Feed temporaneamente indisponibile: {error}", flush=True)
                continue
            if bars[-1].timestamp > last:
                break
        if bars[-1].timestamp != last + args.interval * 60:
            raise ValueError("Persa una candela: sessione interrotta per evitare esecuzioni retroattive.")
        rows = features(bars[-WINDOW - 1:])
        p = advance(p, transition, likelihoods(rows)[-1])
        last = bars[-1].timestamp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    back = modes.add_parser("backtest")
    back.add_argument("csv")
    live = modes.add_parser("paper")
    live.add_argument("--pair", default="XBTUSD")
    live.add_argument("--interval", type=int, default=15, choices=[1, 5, 15, 30, 60, 240, 1440])
    live.add_argument("--poll", type=int, default=15)
    live.add_argument("--once", action="store_true", help="Termina dopo il primo record simulato.")
    for mode in (back, live):
        mode.add_argument("--threshold", type=float, default=0.8)
        mode.add_argument("--capital", type=float, default=250)
        mode.add_argument("--cost-bps", type=float, default=15)
    args = parser.parse_args()
    if not (0 <= args.threshold <= 1 and 0 <= args.cost_bps < 10000 and
            math.isfinite(args.capital) and args.capital > 0 and getattr(args, "poll", 1) > 0):
        parser.error("Controlla soglia, capitale, costi e intervallo di polling.")
    try:
        if args.mode == "paper":
            paper(args)
        else:
            with open(args.csv, newline="", encoding="utf-8-sig") as file:
                bars = [Bar(int(r["timestamp"]), float(r["open"]), float(r["close"]))
                        for r in csv.DictReader(file)]
            print(json.dumps(compare(bars, args), indent=2))
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, f"Errore: {error}\n")


if __name__ == "__main__":
    main()
