# MS 408 Workshop Forensics

**Layout Mechanics, Cross-Scribe Slot Coupling, and Visual-Twin Referentiality in the Voynich Manuscript (Yale Beinecke MS 408)**

Author: **Hinds** (2026) · **Interactive Visual Edition:** [https://voynichtest.github.io/ms408-workshop-forensics/](https://voynichtest.github.io/ms408-workshop-forensics/)

This repository provides a zero-dependency Python 3 replication suite and interactive visual edition examining how the five paleographic hands of **Yale Beinecke MS 408** (vellum radiocarbon-dated 1404–1438) generated text across pre-painted bifolia. All primary tests run directly on the raw Zandbergen–Landini IVTFF transliteration (`data/ZL3b-n.txt`) using only the Python 3 standard library.

![Visual-Twin Double Dissociation: f18v and f23r on one unfolded Quire 3 calfskin versus both plants re-drawn together on f102r2](./images/callout_f18v_f23r_f102r2_twins.jpg)

### Relation to Convergent 2026 Literature & Distinct Contributions

Recent 2026 studies have independently converged on layout-driven slot mechanics and raw cross-line mutual-information collapse in MS 408—most notably **Per E. Kummervold (Dec 2026, `arXiv:2612.17262`, *"Combinatorial grammar without lexical conservation in the Voynich codex"*)** on page-top `p/f` headroom plumes, right-margin slot overwrites, illustration-boundary adaptations, and five-hand line-break decoupling.

Building on that convergent baseline (and foundational findings by Currier 1976, Stolfi, Davis 2020, and Bowern & Lindemann 2021), this repository contributes three specific extensions:

1. **External Referentiality Double Dissociation (`test_referentiality.py`):** Internal line-break and slot-overwrite mechanics alone cannot rule out a line-bounded semantic herbal codebook in which each line records a self-contained note about the depicted plant. Pitting **within-page ingredient labels (`@Lf/@Lp/@L0`)** and **27 cross-quire Petersen/Stolfi Herbal <-> Pharmaceutical "visual twin" plant pairs** directly against **unfolded physical calfskin sessions** inside Hand 1 / Currier A shows that rare stems fail to track either labeled ingredients (`Z = +0.13`) or re-drawn identical plants (`Z = -0.08`, including the `f18v` + `f23r` -> `f102r2` double-plant test), while tracking unrelated plants drafted on the same unfolded calfskin (`Z = +7.29`; `Z = +2.80` deduplicated within-quire).
2. **Allograph-Stripped Cross-Line Mutual Information (`reproduce.py`):** Rather than measuring raw boundary MI where positional margin allographs (`y-` starters, top-line `p/f` plumes, `-am/-om/-m/-dy` closers) could mask underlying lexical continuity, stripping positional margin calligraphy without collapsing interior `-edy` confirms a **92.2% drop** on `Last -> First` and a **100% drop** (`-0.00052` bits) on skip-opener `Last -> 2ndWord`.
3. **Hybrid Shared Table + ~15% On-Page Recency Cache & Joint Two-Slot Coupling (`reproduce.py`):** Using algebraically disjoint non-empty-Core Dirichlet PMI (`r = +0.9138, Z = +11.43`; `76.15%` exact Scribe 2/3 word overlap), shuffle-centered Empirical-Bayes joint interior transitions (`r1 != r2` and `c1 != c2`, `Z = +7.73`), `1.70x–2.04x` one-way `sh- -> qo-` asymmetry across Hands 1–3, and 50/50 Scribe 3 holdout cross-entropy (`6.596` bits/word hybrid vs. `7.397` pure self-citation), we separate shared workshop tables + local ~15% recency drift from both memoryless table sampling and table-free self-citation.

---

## Quickstart (Zero External Dependencies)

Clone the repository and run both verification suites directly against `data/ZL3b-n.txt` (Python 3.8+ standard library only; runtime < 5 seconds):

```bash
git clone https://github.com/Voynichtest/ms408-workshop-forensics.git
cd ms408-workshop-forensics
python3 test_referentiality.py
python3 reproduce.py
```

To browse the interactive two-table simulator, annotated Beinecke folio crops, and technical appendix locally:

```bash
python3 -m http.server 8000
# Open http://localhost:8000/
```

When hosted via GitHub Pages, `index.html` and `experts.html` serve the full interactive visual edition using relative paths (`./...`).

---

## Summary of Empirical Findings

| Test | Empirical Question | Stratified Null / Control | Observed Result | Script |
| :--- | :--- | :--- | :--- | :--- |
| **1. Top-Line Headroom Plumes** | Do interior (`Word #2+`) top-line tokens concentrate tall `p/f` loops across scribes and non-EVA transcriptions? | Lower paragraph lines (`Line 2+`, `Word #2+`) stratified by hand; verified in `ZL3b-n`, `IT2a`, and Glen Claston `GC2a` | **14.12x–16.69x** across Hands 1, 2, 3, and 5 (`17.53% vs 1.24%` in Hand 1; `14.08x` in non-EVA `GC2a`) | `reproduce.py` |
| **2. Margin-Stripped Cross-Line MI** | Does cross-line lexical carry recover after stripping positional calligraphy (`y-`, `p/f -> t/k`, `-am/-om/-m/-dy`, preserving `-edy`)? | Within-line excess mutual information (`+0.07378` bits) vs. `Last -> First` and skip-opener `Last -> 2ndWord` | **92.2% drop** (`+0.00578` bits `Last -> First`); **100% drop** (`-0.00052` bits `Last -> 2ndWord`) | `reproduce.py` |
| **3. Mid-Line Plant-Stem Hops & Obstacles** | How do scribes respond when pre-painted botanical or balneological figures interrupt a line? | Normal mid-line `y-` starter rate (`3.67%`) and normal mid-line closer rate | **3.94x–4.32x** `y-` enrichment immediately after `746` `<->` stem hops (`14.48%`); **2.88x** (Hand 1) and **1.46x** (Hand 2) early closers before obstacles | `reproduce.py` |
| **4. Shared Off-Page Table vs. Pure Self-Citation** | Can table-free on-page self-citation explain cross-scribe lexical and transition structure between Hands 2 and 3? | Empirical independent-slot permutation null (non-empty Core, Dirichlet PMI) and within-line shuffle-centered Empirical-Bayes PMI on strictly joint (`r1 != r2` and `c1 != c2`) interior `ln[1:-1]` pairs | Within-word 3-slot coupling **r = +0.9138** (`Z = +11.43`, **76.15%** exact surface-word overlap); joint interior transition **r = +0.4082** (`Z = +7.73`); **1.70x–2.04x** one-way `sh- -> qo-` asymmetry across Hands 1–3 | `reproduce.py` |
| **5. Within-Quire Label-to-Prose Reference** | Do pharmaceutical/astrological object labels (`@Lf`, `@Lp`, `@L0`) recur as stems in the recipes on that same page? | 5,000 permutations swapping label sets strictly across pages of the **same Quire, Hand, and Currier dialect** | **6.86%** (`19/277`) same-page vs. **6.72% +/- 1.07%** sibling-page null (**Z = +0.13, p = 0.5208**) | `test_referentiality.py` |
| **6. Cross-Quire Visual Twins vs. Physical Calfskin** | Do Petersen/Stolfi Herbal <-> Pharma re-drawings of the **same plant** share rare-stem vocabulary, or does vocabulary track the **unfolded calfskin**? | 10,000 random folio pairs matched on exact `(Hand, Currier Language, Section)` across quires vs. unrelated plants sharing an unfolded Hand 1 Herbal A bifolio | Visual Twins: **0.0452** vs. **0.0457 +/- 0.0057** (**Z = -0.08, p = 0.5155**). Same unfolded skin (unrelated plants): **0.0795** vs. **0.0578 +/- 0.0030** (**Z = +7.29**; `Z = +2.80, p = 0.0035` deduplicated within-quire) | `test_referentiality.py` |

### The `f18v` / `f23r` -> `f102r2` Double Dissociation (All Hand 1, Currier Language A)

Folios `f18v` and `f23r` depict two unrelated full-page plants, yet sit on opposite halves of a single unfolded calfskin in Quire 3 drafted by Hand 1. Eighty folios away in Quire 19 (also Hand 1, Currier A), `f102r2` re-draws both exact roots side-by-side as pharmaceutical ingredients (Fragments 212 and 213):

- **Different plants, same unfolded Quire 3 calfskin (`f18v` vs. `f23r`):** Rare-stem TF-IDF cosine = **0.0894** (nearly double the cross-quire Hand 1 baseline).
- **Same two plants re-drawn together on `f102r2`:** Cosine drops back to background noise (**0.0451** with `f18v`; **0.0312** with `f23r`).

Within a single scribe and Currier dialect, rare stem selection tracks the physical workbench session on an unfolded skin rather than the botanical subject painted on the leaf:

- **Row-by-row layout & bottom-tear control (`f102r2`):** In Quire 19, recipe paragraphs sit *underneath* each row of plant fragments: Paragraph 1 sits intact beneath Row 1 (Fragments 205 = `f47v` and 206 = `f32v`), Paragraphs 2–3 sit intact beneath Row 2 (including Fragment 209 = `f53r`), while Row 3 (Fragments 212 = `f18v` and 213 = `f23r`, labeled `koldarod` and `odalydary`) sits directly above the torn bottom margin where a fourth paragraph could conceivably have been lost. Controlling for that tear directly: Row 1's `f47v` matches its unrelated Quire 6 skin-mate `f42v` (`$Q=F $B=2`) at **0.0853** while dropping to **0.0318** against `f102r2`'s intact Row 1/2 prose, and excluding both Row 3 pairs (`f18v` and `f23r`) leaves **25 fully intact twin pairs** at **0.0458 vs. 0.0457 +/- 0.0059 (`Z = +0.01, p = 0.4777`)**.
- **Concrete EVA examples verified in `ZL3b-n.txt`:** `qokeees` occurs only twice across all 112 Hand 1 / Currier A folios—on `<f18v.6,+P0>` and `<f23r.9,+P0>` (two unrelated plants on opposite halves of Quire 3 Bifolio 2)—and zero times on `f102r2`. Similarly, standalone `chkchy` appears on only 5 folios in the entire manuscript, four of which form two conjugate Hand 1 bifolio pairs (`<f18v.3>` + `<f23r.10>` on Quire 3 Bifolio 2, and `<f42v.4>/<f42v.12>` + `<f47v.3>` on Quire 6 Bifolio 2, whose `f47v` plant is also re-drawn on `f102r2` as Fragment 205), yet `chkchy`, `qokshy` (`<f18v.3>`, `<f23r.8>`), `daiir` (`<f18v.5>`, `<f23r.8>`), and `ykchy` (`<f18v.5>`, `<f23r.8>`) are all absent from `f102r2`. Meanwhile, neither `koldarod` nor `odalydary` (nor any of `f102r2`'s seven labels) recurs as a stem anywhere in `f102r2`'s recipes.

---

## Verbatim Console Output

Running `python3 test_referentiality.py` and `python3 reproduce.py` produces the exact output archived in `data/referentiality_output.txt`:

```text
=== python3 test_referentiality.py ===
Parsed 226 folios/panels (206 with >=25 prose words).

TEST A: WITHIN-QUIRE LABEL-TO-PROSE COUPLING (Same Quire + Same Hand Null)
   Strata tested (>=2 labeled prose pages in same Quire/Hand): 3 strata, 277 content labels
   Same-Page Label -> Prose Skeleton Hit Rate:   6.86% (19/277)
   Same-Quire Sibling Page Null Mean +/- SD:     6.72% +/- 1.07%
   Result: Z = +0.13, permutation p = 0.5208

TEST B: CROSS-QUIRE VISUAL TWIN COUPLING (Same Painted Plant, Distant Skins)
   Verified Herbal <-> Pharma Twin Pairs tested: 27 pairs
   Visual Twin Rare-Stem TF-IDF Cosine:          0.0452
   Hand/Dialect/Section-Matched Non-Twin Null:   0.0457 +/- 0.0057
   Result: Z = -0.08, permutation p = 0.5155
   Spotlight (f18v & f23r -> f102r2): cos(f18v,f102r2)=0.0451, cos(f23r,f102r2)=0.0312 vs cos(f18v,f23r same skin)=0.0894

TEST C: POSITIVE CONTROL — SAME UNFOLDED CALFSKIN, DIFFERENT PLANTS (Hand 1 Herbal A)
   Same-Bifolio Different-Plant Pairs (145 pairs):  TF-IDF Cosine = 0.0795
   Cross-Quire Different-Plant Baseline:         TF-IDF Cosine = 0.0578 +/- 0.0030
   Result: Z = +7.29

=== python3 reproduce.py ===
Loaded ZL3b-n.txt: 206 prose folios/panels, 35,021 prose tokens.

1. PER-SCRIBE CONSISTENCY (Testing Currier A Hand 1 & Folio 1r vs. Currier B Hands 2-3)
   Hand 1   (112 fols) | Line-1 mid p/f: 17.53% vs 1.24% (14.12x) | Lev<=2 mid-line=14.30% vs wrap=7.99%
   Hand 2   ( 46 fols) | Line-1 mid p/f: 19.51% vs 1.32% (14.73x) | Lev<=2 mid-line=12.44% vs wrap=8.24%
   Hand 3   ( 31 fols) | Line-1 mid p/f: 16.68% vs 1.13% (14.70x) | Lev<=2 mid-line=10.73% vs wrap=5.27%
   Hand 4   (  9 fols) | Line-1 mid p/f:  9.65% vs 2.32% ( 4.16x) | Lev<=2 mid-line=14.66% vs wrap=6.35%
   Hand 5   (  7 fols) | Line-1 mid p/f: 33.58% vs 2.01% (16.69x) | Lev<=2 mid-line=11.92% vs wrap=1.28%
   Hand f1r (  1 fols) | Line-1 mid p/f: 18.18% vs 5.26% ( 3.45x) | Lev<=2 mid-line=13.51% vs wrap=0.00%

2. STRIPPING POSITIONAL MARGIN CALLIGRAPHY (y-, p/f->t/k, -am/-om/-m/-dy; NO -edy collapse)
   Within-Line Excess MI:            +0.07378 bits (100.0%)
   Line-Wrap (Last -> First) MI:     +0.00578 bits (+7.8% kept -> 92.2% drop)
   Skip-Opener (Last -> 2ndWord) MI: -0.00052 bits (-0.7% kept)
   Plant-Stem Hops (<->): y- right after stem = 14.48% (108/746) vs normal mid-line 3.67% (3.94x)

3. SHARED EXTERNAL TABLE vs. FREEHAND SLOT SELF-CITATION ('MODEL B')
   Disjoint Non-Empty-Core 3-Slot Within-Word PMI (S2 vs S3): r = +0.9138 | Empirical Independent-Slot Null = +0.0036 +/- 0.0796 (Z = +11.43)
   Strict Joint (r1!=r2 & c1!=c2) Interior ln[1:-1] Shuffle-Centered PMI: r = +0.4082 | Within-Line Shuffle Null = +0.0017 +/- 0.0526 (Z = +7.73)
   Strict Joint (r1!=r2 & c1!=c2) Full Margin-Stripped Shuffle-Centered PMI: r = +0.5594 | Within-Line Shuffle Null = -0.0023 +/- 0.0500 (Z = +11.23)
   Scribe 3 tokens whose EXACT full word also appears in Scribe 2: 76.15% (8344/10957)
   Hand 1 Directional Asymmetry: (sh- -> qo-) = 139 vs (qo- -> sh-) =  73 (1.90x one-way; symmetric edit mutation = 1.00x)
   Hand 2 Directional Asymmetry: (sh- -> qo-) = 405 vs (qo- -> sh-) = 238 (1.70x one-way; symmetric edit mutation = 1.00x)
   Hand 3 Directional Asymmetry: (sh- -> qo-) = 298 vs (qo- -> sh-) = 146 (2.04x one-way; symmetric edit mutation = 1.00x)

4. COMBINATORIAL 3-SLOT CAPACITY & ~70% HAPAX TAIL
   Prose vocabulary: 7,170 unique word types, 4,918 hapax legomena (68.6%)
   Top 500 base skeletons (collapsing e/ee, i/ii, p/f plumes) cover 73.00% of all tokens
   22 Starters x 25 Normalized Cores x 28 Endings = 15,400 base combinations (16x16 UI grid is a grouped 2D summary map, not a 256-word ceiling)

5. FOLIO 76r MARGIN ROW-HEADER CHECK
   Standalone 'q' in prose: 0 / 35,021 tokens | Folio 76r *L0 margin column: ['s', 'd', 'q', 's', 'o', 'l', 'k', 'r', 's']
```

---

## Repository Structure

- `reproduce.py` — Standalone zero-dependency Python 3 verification suite for per-scribe headroom plumes, margin-allograph-stripped cross-line mutual information, disjoint non-empty-Core 3-slot Dirichlet PMI, shuffle-centered Empirical-Bayes joint interior transition PMI, directional asymmetry, combinatorial capacity, and `f76r` margin row headers.
- `test_referentiality.py` — Standalone zero-dependency Python 3 permutation suite testing within-quire label-to-prose stem coupling (`Test A`), cross-quire Petersen/Stolfi Herbal <-> Pharma visual-twin coupling (`Test B`), and same-calfskin unrelated-plant session similarity (`Test C`).
- `data/ZL3b-n.txt` — Raw Zandbergen–Landini IVTFF v2.0 EVA transliteration of MS 408 (`411,671` bytes), including header metadata for quires (`$Q`), bifolia (`$B`), sections (`$I`), Currier dialects (`$L`), and Davis paleographic hands (`$H`).
- `data/referentiality_output.txt` — Deterministic console log from running `test_referentiality.py` and `reproduce.py`.
- `data/forensic_data.json` — Machine-readable summary dataset powering the interactive word-chart simulator, cipher control benchmarks, and bifolio seriation tables.
- `index.html`, `experts.html`, `app.js`, `styles.css`, `images/` — Interactive visual guide, grouped 16x16 word-chart walkthrough, annotated Beinecke IIIF crops, and technical appendix.

---

## Scope & Boundary Conditions

1. **What the evidence rules out:** Continuous wrapped natural-language prose across line breaks (`92.2%–100%` cross-line mutual-information collapse even after stripping positional margin calligraphy), unedited phonetic dictation of speech (`14.1x–16.7x` top-line interior `p/f` headroom plumes and `3.9x–4.3x` mid-line `y-` restarts across painted plant stems), pure table-free on-page self-citation (`76.15%` exact Scribe 2/3 word overlap, `Z = +11.43` disjoint 3-slot coupling, `1.7x–2.0x` one-way `sh- -> qo-` asymmetry across hands, and `+1.15` bits/word predictive gain on Line 1 of fresh folios), and referential botanical/pharmaceutical vocabulary tied to the depicted plants (`Z = +0.13` label-to-prose; `Z = -0.08` across 27 visual-twin pairs vs. `Z = +7.29` on shared calfskins).
2. **Remaining observational boundary:** Purely internal and referential corpus statistics cannot distinguish between shared workshop tables built strictly to generate an untranslatable collector's codex and an unattested, non-referential line-bounded procedural table whose entries bore no lexical coupling to the adjacent plant illustrations or ingredient labels.

---

## Data Provenance & Scholarly Credits

- **Manuscript Scans:** Courtesy of the **Beinecke Rare Book and Manuscript Library, Yale University** (`MS 408`, Public Domain CC0).
- **Transliteration Corpus:** René Zandbergen and Gabriel Landini, *EVA & IVTFF v2.0 Transliteration (`ZL3b-n.txt`)*, maintained at [voynich.nu](https://www.voynich.nu/transcr.html). Cross-checked against Takeshi Takahashi (`IT2a`) and Glen Claston (`GC2a v101`).
- **Foundational Scholarship:** Builds upon Prescott Currier (1976) on line-bounded behavior and A/B dialects; Mary D'Imperio (1978) on marginal key columns; Hugh O'Neill, Theodor Petersen, Jorge Stolfi, and René Zandbergen on Herbal–Pharmaceutical botanical twin correspondences; Lisa Fagin Davis (2020) on the five paleographic hands (`Hands 1–5`); Claire Bowern and Luke Lindemann (2021); Torsten Timm and Andreas Schinner (2020); Gordon Rugg (2004); Michael Greshko (2025); and Per E. Kummervold (2026, `arXiv:2612.17262`).

---

## Citation & License

Code and analytical text are released under the [MIT License](./LICENSE). See [`CITATION.cff`](./CITATION.cff) for structured citation metadata compatible with GitHub and Zenodo DOI archival.
