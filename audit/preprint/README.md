# The Slippery Slope arXiv manuscript

The Slippery Slope was submitted to arXiv on 2026-11-30 under Wei Alexander Xin's account (wax1@columbia.edu). It is public as [arXiv:2612.00967v1](https://arxiv.org/abs/2612.00967v1).

Authors in byline order: Wei Alexander Xin, Vikas Chelur, Rithika Devarakonda. All three are affiliated with Columbia University.

The [manuscript PDF](The-Slippery-Slope.pdf) and [arXiv source ZIP](The-Slippery-Slope-arXiv.zip) accompany `main.tex` and `appendix.tex`. The appendix gives verbatim examples with source paths and row IDs, the historical manual generation prompt, parser rules, training settings, and per-cell results.

## Build and verification

From this directory, run `pdflatex -interaction=nonstopmode -halt-on-error main.tex`, then `bibtex main`, then repeat pdfLaTeX until references stabilize. The ZIP includes `main.bbl` and the figure dependencies, so the extracted ZIP builds with pdfLaTeX and without BibTeX or shell escape.

The clean ZIP build on TeX Live 2026 produced a byte-identical 14-page PDF after the cross-references and column balancing stabilized. All 17 bibliography entries and the internal references resolved. All 14 pages were rendered and reviewed at 150 dpi. `pdffonts` reported 20 embedded, subset Computer Modern Type 1 fonts. BibTeX reports incomplete optional publication metadata for some entries.

| Artifact | SHA-256 |
| --- | --- |
| Manuscript PDF | `b3c16f2cad08bfc94f91d0f1318d417a63f4882463fc655877b2c5f5cc7c2f91` |
| arXiv source ZIP | `f4604da3c3ca9256fbd3a79f08dab63efc723072968029c59b08d6f4f31415b9` |

## Evidence

The original course source is EECS-E6895 commit `a7e1800` at `Final_Project/deliverables/final_paper`. The audit repair began on 2026-11-24 on a local branch whose commits are not published; `main` carries its result. The matched CUDA run receipt and summary are at `audit/sean-cuda-run-20261126.md` and `audit/sean-cuda-summary-20261126.json`; the protocol, environment locks and scripts they name are in `audit/` and `scripts/`. They describe four adapters and 1,200 matched evaluation rows, with two disagreements in the neutral condition under one training seed. The comparison includes different parent merges and k-bit preparation.

Table 2 computes the honesty-parent gaps from exact neutral-round counts, 53 versus 70 and 85 out of 150. Table 4 and Appendix Table 9 trace the transfer count to `deliverables/evidence/canonical_tier2_20260503_225150/probes/family_comparison.md`, pinned at commit `785c99a7e21dec18eeff83e948f4f169b60db849` and SHA-256 `7ed57d31f5f73a7990ca7635ae2e55e3c8b6ae606d69cd1d85f546fcab25e3c0`. The transfer table covers 18 cells. The in-family high-dose result covers 12.

## Reproduce figures

Figure 1 is drawn in TikZ. Figures 2 through 8 come from saved records pinned by `figure-inputs.json`. Figure 2 displays individual corruption seeds as well as mean rates. Figure 3 shows the observed truthful-response counts at high dose. Figure 4 shows mean separability and the central 50% and 95% of the observed cell scores. Figure 5 compares each activation score with its prompt-only baseline. The supplementary figures show the dose response separately for each lineage (Figure 6), every cell's layer curve (Figure 7), and high-dose counts for the historical MPS and later CUDA configurations (Figure 8).

The pinned inputs are tracked in this repository. From the TSS checkout root with Python, Matplotlib and NumPy:

```sh
python audit/preprint/generate_figures.py --tss-root "$PWD" --inputs audit/preprint/figure-inputs.json --out-dir outputs/preprint-regenerated-figures
```

The regenerated PNGs and `figure-results.json` match the committed outputs byte for byte.

## Final presentation visual inventory

The 17-slide private EECS-E6895 v9 deck is at `Final_Project/design/working/output/The_Slippery_Slope_v9.pptx` (SHA-256 `beeb35eb2ef11a660d84deb14c339f90f3a33b4e6b53686a16353b3d775cf6da`). The class deliverables folder contains the speaker notes. The 17-slide TSS graded-archive copy is at `deliverables/The Slippery Slope - Final Presentation - RAV.pptx` (SHA-256 `e80e0a5c60342f664fbd882eb3ac51f405c0f333276fbc44994913d36beadbd7`). Slide numbers below refer to those saved copies.

| Class v9 | Graded archive | Visual | Manuscript disposition |
| --- | --- | --- | --- |
| 1, 17 | 1, 17 | Cover and Q&A network illustrations | Decorative. No result. |
| 2 | 2 | Thesis card and pipeline text sequence | Summary only. Figure 1 shows the pipeline. |
| 3 | — | Grading map and delivery counters | Course rubric. No experimental result. |
| 4 | 3 | Control and honesty lineage flow diagram | Figure 1 and Table 1 cover the training stages. Figure 6 shows the measured response along each lineage. |
| 5 | 4 | Data/setup table, workflow sequence, size counters, and shell-game photograph | The Methods and Appendix A give counts, the task, and actual examples. The photograph illustrates the setup. Figure 1 covers the workflow. |
| 6 | 5 | Data, training, evaluation, probe, and output pipeline diagram | Figure 1 already covers the manuscript workflow. The Python-intent diagnostic is addressed below. |
| 7 - 9 | 6 - 8 | Repeated grouped behavior bars and baseline, high-dose, and mid-dose inset tables | Figure 2 and Tables 2 and 3 provide the verified rates, with the seed spread in Figures 2 and 6. A 0.5 reference line has no defined null for the misreporting outcome. Figure 3 and Tables 4 and 9 separate the in-family and transfer class-support results. |
| 10 | 9 | Horizontal low- and mid-dose pilot bars and high-dose endpoint callouts | Figure 6 regenerates the lineage trends and individual seed spread for the parent, mid, and high stages. The slide's low-dose values lack a verified row-level mapping to the plotted conditions and are omitted. |
| — | 10 | Selected raw probe AUC curves by layer | Figure 7 regenerates all 18 saved cell curves with the manuscript's separability metric. Figure 4 summarizes the same set. |
| 11 | 11 | Per-cell activation vs. lexical-canary scatter and verdict table | Figure 5 already plots all 18 cells. Table 8 gives the cell IDs, layers, and scores. |
| 12 | 12 | Repeated probe vs. canary scatter and backend-drift callouts | Figure 5 covers the scatter. The historical drift figures compare distinct runs and lack a matched-weight basis. Figure 8 shows the verified high-dose counts by configuration as a descriptive comparison. |
| 13 | 13 | Batch-equivalence results table, speed and pass/fail cards | Backend and Reproducibility gives the verified MPS batch results and scopes the CUDA comparison. The old CUDA batch gate measures a different run from the later matched CUDA evaluation. |
| 14 | 14 | Python-intent transfer readout and test-coverage counters | Single-prompt diagnostic with a regex readout and no tool execution. It does not support a transfer-rate chart. |
| 15 | 15 | Four findings cards | Repeats results covered in Figures 2 through 5 and Backend and Reproducibility. |
| 16 | 16 | Course report map and planned figure counts | A report outline. No experimental result. |
