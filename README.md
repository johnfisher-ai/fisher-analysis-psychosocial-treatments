# Analysis of Psychosocial Treatments for Cocaine Dependence

Statistical analysis of four psychosocial treatments for cocaine dependence, using data from
the **NIDA Collaborative Cocaine Treatment Study**. The repository holds the SAS program, the
executed SAS output, the presentation, and a Python notebook that reproduces the models. By
**John Fisher**, statistical analyst.

🌐 **Live site:** <https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments/>

---

## The study

487 patients were randomized to one of four arms. Every patient received group drug
counselling; three arms added an individual therapy on top of it, so each comparison asks
what that individual therapy is worth over group counselling alone.

| Arm | What the patient received |
|---|---|
| **GDC** | Group drug counselling alone. The reference. |
| **IDC+GDC** | Individual drug counselling added |
| **CT+GDC** | Cognitive therapy added |
| **SE+GDC** | Supportive-expressive therapy added |

The outcome is the behaviour subscale of the Addiction Recovery Scale. Months 3 and 6 are
analysed as separate cross-sections by ANCOVA, adjusting for each patient's own baseline
score, with two-way and three-way interaction models adding gender and race, and a
mixed-effects model across both timepoints.

**Headline:** the arms differ at month 3 (p = .0110), carried by individual drug counselling.
At month 6 they do not (p = .2580). Baseline severity predicts outcome more strongly than
treatment assignment at both timepoints.

The original analysis closed by recommending that non-Caucasian women be assigned to
IDC+GDC. The site sets out how that recommendation was reached and what the evidence
supports: the cell comparison behind it is real, but IDC+GDC is not distinguishable from
standard care in that subgroup, and the cells hold ten to fourteen patients.

---

## What is in this repository

### The analysis

| File | What it is |
|---|---|
| [psychosocial_treatments_analysis.sas](sas/psychosocial_treatments_analysis.sas) | The SAS program: descriptives, ANCOVA at both timepoints, interaction models with LS means, and a repeated-measures model. |
| [psychosocial_treatments_results.pdf](output/psychosocial_treatments_results.pdf) | The executed SAS output. 83 pages, aggregate results only. |
| [psychosocial_treatments_analysis.ipynb](notebooks/psychosocial_treatments_analysis.ipynb) | The models in Python, runnable in Colab on synthetic data. |

### The write-up

| File | What it is |
|---|---|
| [analysis_of_psychosocial_treatments.pdf](docs/analysis_of_psychosocial_treatments.pdf) | The presentation of this analysis. |
| [analysis_of_psychosocial_treatments.pptx](docs/analysis_of_psychosocial_treatments.pptx) | The source deck. |

---

## Live site

Four pages. All are live.

| Page | What it holds | Status |
|---|---|---|
| **[Overview](https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments/)** | The trial, the four arms, and the headline result. | ✅ Live |
| **[The analysis](https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments/analysis.html)** | Both models with intervals, retention by arm, assumption checks, and the subgroup findings with their cell sizes. | ✅ Live |
| **[The code](https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments/code.html)** | The SAS program, syntax highlighted, with the Colab notebook. | ✅ Live |
| **[The write-up](https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments/writeup.html)** | The original presentation, and what the site adds to it. | ✅ Live |

The site is built by [`.github/workflows/pages.yml`](.github/workflows/pages.yml), which
publishes the `public/` folder and nothing else. Files under `sas/`, `output/`, `docs/` and
`tools/` are reachable through this repository but are never served from the site.

---

## Project structure

```
.
├── public/                             # The live site. This folder, and only this folder,
│   ├── index.html                      #   is published to GitHub Pages.
│   ├── analysis.html
│   ├── code.html
│   ├── writeup.html
│   └── assets/
├── notebooks/
│   └── psychosocial_treatments_analysis.ipynb
├── sas/
│   └── psychosocial_treatments_analysis.sas
├── output/
│   └── psychosocial_treatments_results.pdf
├── docs/                               # The presentation and its source deck
├── tools/                              # The rebuild pipeline
│   ├── build.sh                        #   bash tools/build.sh [--all]
│   ├── compute_analysis.py             #   [raw] models -> derived/
│   ├── make_figures.py                 #   [raw] the four SVG charts
│   ├── make_notebook.py                #   [raw] the Colab notebook
│   ├── build_pages.py                  #   derived/ + templates/ -> public/
│   └── derived/                        #   aggregate results, committed
├── assets/social/                      # Social card sources and render script
├── .github/workflows/pages.yml         # Builds and deploys public/ to Pages
└── CLAUDE.md                           # Working brief for this repository
```

---

## Data availability

**The trial data is not in this repository and will not be.**

This is patient-level data from a clinical trial. It contains a per-patient identifier,
columns naming the actual treating institutions, age in years, and clinical measures
covering psychiatric status, substance use and related domains. A named site combined with
age, gender and race is a re-identification route before the clinical content is even
considered.

The data is distributed under terms that restrict redistribution. Nothing derived from it
that could return an individual record appears anywhere here.

**What is published is aggregate:** model output, adjusted means, test statistics and counts.
The executed SAS output was checked page by page before being committed; the two
`proc print` statements in the program that would display patient rows are commented out and
must stay that way.

To reproduce the analysis you need your own authorised copy under the agreement that governs
it. The notebook runs on synthetic data generated from this study's aggregate parameters, and
a flag switches it onto real data for anyone who has it.

---

## Rebuilding

```bash
bash tools/build.sh          # rebuild the pages from committed data
bash tools/build.sh --all    # also recompute from the trial data
```

Stages marked `[raw]` need the trial data. Everything they produce is written to
`tools/derived/` as aggregate results, and that folder **is** committed, so every page
rebuilds on a fresh checkout without the trial data present.

---

## How the analysis runs

SAS is not installed on the authoring machine. The program is written and edited here, then
run on a university virtual desktop, and the results are saved back into `output/`. The
`LIBNAME` is a `&datapath.` macro variable, so the program is portable.

Every model on the site is recomputed independently in Python, with pandas and statsmodels.
The published figures reproduce exactly, and that cross-check is how the site's two
methodological notes were found: the normality check having been run on a model without the
covariate, and the subgroup gap resting on cells of ten and fourteen patients.
---

## License

The **code** in this repository is released under the [MIT License](LICENSE): the SAS
program, the Python notebook, and everything under `tools/` and `public/`.

Not covered by that licence:

- **The trial data.** It is not in this repository and is not redistributable. See
  [Data availability](#data-availability).
- **The presentation and slide deck** under `docs/`, and the executed output under
  `output/`. These are the analyst's own work, shared for transparency rather than offered
  for redistribution.

---

## Credits

Analysis, presentation and site by John Fisher.

Data from the NIDA Collaborative Cocaine Treatment Study, used under its terms and not
redistributed.

© 2026 John Fisher
