"""Controllo di salute della wiki (`wiki/`): l'operazione «lint» descritta in `wiki/README.md` §4.3.

Versione generica dallo standard di avvio progetto del second brain (origine: doccap/cherri, 2026-10-25).

    python -m scripts.wiki_lint          # solo errori (link rotti, frontmatter, pagine fuori indice, segreti, log)
    python -m scripts.wiki_lint --all    # anche avvisi (pagine orfane, pagine non aggiornate da 30 giorni)

Esce con codice 1 se ci sono errori. Nessuna dipendenza oltre la libreria standard.
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "wiki"
REQUIRED = ("title", "type", "status", "updated", "sources")
TYPES = {"schema", "indice", "log", "panoramica", "persona", "servizio", "funzione", "concetto", "storia",
         "domanda", "fonte", "stato"}
STATUSES = {"attivo", "proposta", "dismesso", "storico"}
STALE_DAYS = 30

LINK = re.compile(r"\]\(([^)\s]+)\)")
FENCE = re.compile(r"^```.*?^```", re.S | re.M)
INLINE_CODE = re.compile(r"`[^`\n]*`")
LOG_ENTRY = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\] (ingest|query|lint|schema) \| \S")
# Schemi dei segreti più comuni: token JWT, chiavi Google, Groq, OpenAI/Anthropic, Render, Meta, URL con password.
SECRETS = [
    re.compile(r"eyJ[A-Za-z0-9_-]{30,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    re.compile(r"gsk_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"rnd_[A-Za-z0-9]{20,}"),
    re.compile(r"\b(?:IGAA|EAA)[A-Za-z0-9]{40,}"),
    re.compile(r"postgres(?:ql)?://[^\s:/@]+:[^\s@]+@"),
]


def frontmatter(text: str) -> dict | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    meta = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            meta[key.strip()] = value.strip()
    return meta


def links(text: str) -> list[str]:
    """Destinazioni dei link Markdown relativi, esclusi quelli nei blocchi di codice."""
    text = INLINE_CODE.sub("", FENCE.sub("", text))
    out = []
    for target in LINK.findall(text):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        out.append(target.split("#", 1)[0])
    return out


def check(root: Path = ROOT, today: dt.date | None = None) -> tuple[list[str], list[str]]:
    today = today or dt.date.today()
    errors: list[str] = []
    warnings: list[str] = []
    pages = sorted(root.rglob("*.md"))
    rel = {p: p.relative_to(root).as_posix() for p in pages}
    inbound: dict[Path, set[Path]] = {p: set() for p in pages}

    for page in pages:
        name = rel[page]
        text = page.read_text(encoding="utf-8")

        meta = frontmatter(text)
        if meta is None:
            errors.append(f"{name}: frontmatter mancante")
        else:
            missing = [k for k in REQUIRED if k not in meta]
            if missing:
                errors.append(f"{name}: frontmatter senza {', '.join(missing)}")
            if meta.get("type") and meta["type"] not in TYPES:
                errors.append(f"{name}: type sconosciuto «{meta['type']}»")
            if meta.get("status") and meta["status"] not in STATUSES:
                errors.append(f"{name}: status sconosciuto «{meta['status']}»")
            try:
                updated = dt.date.fromisoformat(meta.get("updated", ""))
                if (today - updated).days > STALE_DAYS and meta.get("status") == "attivo":
                    warnings.append(f"{name}: non aggiornata dal {updated}")
            except ValueError:
                errors.append(f"{name}: updated non è una data AAAA-MM-GG")

        # Le fonti sono copie immutabili: i loro link relativi interni possono non esistere più, non si correggono.
        frozen = name.startswith("sources/") and name != "sources/README.md"
        for target in links(text):
            if not target:
                continue
            dest = (page.parent / target).resolve()
            if not dest.exists():
                if not frozen:
                    errors.append(f"{name}: link rotto → {target}")
            elif dest in inbound and dest != page:
                inbound[dest].add(page)

        for pattern in SECRETS:
            if pattern.search(text):
                errors.append(f"{name}: possibile segreto ({pattern.pattern[:12]}…): toglierlo subito")

    # Ogni pagina deve essere raggiungibile dal catalogo: le fonti da sources/README.md, il resto da index.md.
    index, sources_index = root / "index.md", root / "sources" / "README.md"
    for page in pages:
        if page in (index,):
            continue
        catalog = sources_index if rel[page].startswith("sources/") and page != sources_index else index
        if catalog.exists() and catalog not in inbound[page]:
            errors.append(f"{rel[page]}: non elencata in {rel[catalog]}")
        if not (inbound[page] - {index, sources_index}) and rel[page] not in ("README.md", "log.md") \
                and not rel[page].startswith("sources/"):
            warnings.append(f"{rel[page]}: orfana (nessun link da altre pagine oltre all'indice)")

    log = root / "log.md"
    if log.exists():
        last = None
        for line in log.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                m = LOG_ENTRY.match(line)
                if not m:
                    errors.append(f"log.md: voce fuori formato «{line}»")
                    continue
                if last and m.group(1) < last:
                    errors.append(f"log.md: voce del {m.group(1)} dopo una del {last} (il log è solo in aggiunta)")
                last = m.group(1)
    else:
        errors.append("log.md mancante")

    return errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--all", action="store_true", help="mostra anche gli avvisi")
    args = parser.parse_args()
    errors, warnings = check()
    for e in errors:
        print(f"ERRORE  {e}")
    if args.all:
        for w in warnings:
            print(f"avviso  {w}")
    print(f"{len(errors)} errori, {len(warnings)} avvisi" + ("" if args.all else " (--all per vederli)"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
