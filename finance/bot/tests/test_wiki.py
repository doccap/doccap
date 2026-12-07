"""La wiki (`wiki/`) resta sana: nessun link rotto, frontmatter completo, ogni pagina in indice, nessun segreto."""
import datetime as dt

from scripts.wiki_lint import check


def test_wiki_has_no_errors():
    errors, _ = check()
    assert errors == []


def test_lint_finds_problems(tmp_path):
    (tmp_path / "index.md").write_text(
        "---\ntitle: I\ntype: indice\nstatus: attivo\nupdated: 2026-10-11\nsources: []\n---\n[a](a.md)\n")
    (tmp_path / "log.md").write_text(
        "---\ntitle: L\ntype: log\nstatus: attivo\nupdated: 2026-10-11\nsources: []\n---\n"
        "## [2026-10-11] ingest | uno\n## [2026-10-10] boh | due\n")
    (tmp_path / "a.md").write_text("# senza frontmatter\n[rotto](b.md) `[codice](c.md)` token eyJ" + "x" * 40 + "\n")
    (tmp_path / "orfana.md").write_text(
        "---\ntitle: O\ntype: concetto\nstatus: attivo\nupdated: 2026-01-01\nsources: []\n---\n")
    errors, warnings = check(tmp_path, today=dt.date(2026, 10, 11))
    text = "\n".join(errors)
    assert "a.md: frontmatter mancante" in text
    assert "link rotto → b.md" in text and "c.md" not in text
    assert "possibile segreto" in text
    assert "orfana.md: non elencata in index.md" in text
    assert "voce fuori formato" in text
    assert any("orfana.md: non aggiornata" in w for w in warnings)
