"""Genera un CSV sintetico deterministico per verificare la CLI, senza dati personali."""
import csv
import math
import sys


def sample_rows():
    previous = 100.0
    for i in range(600):
        close = 100 * math.exp(0.06 * math.sin(i / 16) + 0.012 * math.sin(i / 2.7))
        yield (1704067200 + i * 900, round(previous, 8), round(close, 8))
        previous = close


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("timestamp", "open", "close"))
    writer.writerows(sample_rows())


if __name__ == "__main__":
    main()
