# Finance Bot — guida per agenti

Simulatore spot per misurare il filtro di confidenza HMM.

Questo file è solo la porta d'ingresso, valida per qualunque agente (Claude Code, Codex, ChatGPT, altri).
**L'unica fonte di tutto il progetto è la wiki in [`wiki/`](wiki/README.md)**: regole, decisioni, stato attuale,
architettura, insidie, storia e direzione futura. Non scrivere conoscenza in questo file né in altri fuori dalla wiki.

## Prima di lavorare

1. `git status -sb` (se c'è un remote: `git fetch` e `main` allineato a `origin/main`).
2. **Avvio leggero:** `CLAUDE.md` carica già questo file e lo [stato](wiki/status.md); agli agenti che non leggono
   `CLAUDE.md` bastano questi due. Il resto **non si legge all'avvio**, si apre quando il lavoro lo richiede:
   - [`wiki/concepts/constraints.md`](wiki/concepts/constraints.md): le regole non negoziabili, prima di una scelta che le tocca;
   - [`wiki/tech/pitfalls.md`](wiki/tech/pitfalls.md): prima di toccare un servizio, il deploy o le prove;
   - [`wiki/index.md`](wiki/index.md): per trovare la pagina che serve al lavoro;
   - [`wiki/README.md`](wiki/README.md): prima dell'ingest o di creare pagine nuove.

## Dopo aver lavorato

Fai l'**ingest della sessione** nella wiki (`wiki/README.md` §4.1): riscrivi `wiki/status.md`, aggiungi decisioni,
insidie e cronologia, aggiorna le pagine toccate, l'indice e il log; lancia `python3 -m scripts.wiki_lint`
(e i test, se ci sono). Poi aggiorna la pagina del progetto nel second brain (`~/second-brain`, `/sync-projects`).
