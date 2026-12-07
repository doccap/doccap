"""Controlli sui vincoli della simulazione e sugli entry point reali."""
import json
import subprocess
import sys
from types import SimpleNamespace

import numpy as np
import pytest

import regime_bot as bot
from scripts.sample_prices import sample_rows


def bars():
    return [bot.Bar(*row) for row in sample_rows()]


def options(threshold=0.8):
    return SimpleNamespace(capital=250, cost_bps=15, threshold=threshold)


def record_accounts(monkeypatch, data, threshold):
    instances = []
    original = bot.Account

    class RecordedAccount(original):
        def __init__(self, capital, cost):
            super().__init__(capital, cost)
            self.history = []
            instances.append(self)

        def signal(self, p, trend, threshold, price):
            super().signal(p, trend, threshold, price)
            self.history.append((p.copy(), trend, price, self.cash, self.units))

    with monkeypatch.context() as context:
        context.setattr(bot, "Account", RecordedAccount)
        result = bot.compare(data, options(threshold))
    return instances, result


def test_zero_threshold_matches_every_position(monkeypatch):
    accounts, result = record_accounts(monkeypatch, bars(), 0)
    assert result["senza_filtro"] == result["con_filtro"]
    assert accounts[0].entries > 0
    for left, right in zip(accounts[0].history, accounts[1].history):
        np.testing.assert_array_equal(left[0], right[0])
        assert left[1:] == right[1:]
    assert accounts[0].cash == accounts[1].cash


def test_future_closes_do_not_change_prior_signals(monkeypatch):
    data = bars()
    cutoff = 480
    changed = data[:cutoff] + [bot.Bar(b.timestamp, b.open, b.close * 1.5) for b in data[cutoff:]]
    first, _ = record_accounts(monkeypatch, data, 0.8)
    second, _ = record_accounts(monkeypatch, changed, 0.8)
    count = cutoff - int(len(data) * 0.7) + 1
    for a, b in zip(first, second):
        for left, right in zip(a.history[:count], b.history[:count]):
            np.testing.assert_array_equal(left[0], right[0])
            assert left[1:] == right[1:]


def test_equal_costs_and_round_trip(monkeypatch):
    accounts, _ = record_accounts(monkeypatch, bars(), 0.8)
    for account in accounts:
        assert account.cost == 0.0015
    account = bot.Account(250, 0.0015)
    account.signal(np.array([1., 0, 0, 0]), 1, 0.8, 100)
    account.sell(100)
    assert account.cash == pytest.approx(250 * (1 - 0.0015) / (1 + 0.0015))


def test_snapshot_excludes_open_candle(monkeypatch):
    data = bars()
    payload = {"error": [], "result": {"XXBTZUSD": [
        [b.timestamp, b.open, 0, 0, b.close] for b in data], "last": data[-1].timestamp}}
    import io
    monkeypatch.setattr(bot, "urlopen", lambda *a, **k: io.StringIO(json.dumps(payload)))
    closed, current = bot.snapshot("XBTUSD", 15)
    assert closed == data[:-1]
    assert current == data[-1]


def test_paper_once_uses_closed_history(monkeypatch, capsys):
    data = bars()
    monkeypatch.setattr(bot, "snapshot", lambda *a: (data[:-1], data[-1]))
    monkeypatch.setattr(bot.time, "sleep", lambda *a: pytest.fail("--once non deve attendere"))
    args = options()
    args.pair, args.interval, args.once = "XBTUSD", 15, True
    bot.paper(args)
    record = json.loads(capsys.readouterr().out)
    _, p = bot.fit(bot.likelihoods(bot.features(data[:-1])))
    assert record["probabilita"] == round(float(p.max()), 4)
    assert record["prezzo_simulato"] == data[-1].close


def test_backtest_cli(tmp_path):
    sample = subprocess.run([sys.executable, "-m", "scripts.sample_prices"], check=True, capture_output=True)
    path = tmp_path / "sample.csv"
    path.write_bytes(sample.stdout)
    result = subprocess.run([sys.executable, "regime_bot.py", "backtest", str(path), "--threshold", "0"],
                            check=True, capture_output=True, text=True)
    summary = json.loads(result.stdout)
    assert summary["senza_filtro"] == summary["con_filtro"]
