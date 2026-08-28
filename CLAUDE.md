# fisher-analysis-psychosocial-treatments

**Analysis of Psychosocial Treatments for Cocaine Dependence**, using data from the
**NIDA Collaborative Cocaine Treatment Study**. Analysis dated December 9, 2025.

487 patients were randomized to one of four treatment arms and followed monthly. The
analysis compares the arms on the Addiction Recovery Scale behaviour subscale
(`BEH_ARS`) using ANCOVA adjusted for baseline, tests gender and race interactions, and
fits a mixed-effects model across months 3 and 6.

**Author: John Fisher.** Repo: `johnfisher-ai/fisher-analysis-psychosocial-treatments`.

---

## 1. The data must never enter this repository

This is the section that matters most, and it is stricter than either previous study.

`../source/finalcoke.sas7bdat` is **patient-level data from a real clinical trial**: 2,697
rows across 487 patients, 76 columns. It contains, among other things:

- a per-patient identifier, and two columns naming the actual treating institutions
- `AGE` in years, plus `GENDER`, `RACE`, `MAR_STAT`, `JOB`, `EDUCATE`
- psychiatric measures including `BDI`, `BAI`, `GSI`, `SIGHD17`, `HAM27`
- **suicidality items** (`SUIPU`, `SUIPR`, and their baseline counterparts)
- substance use (`DAYSUSED`, `M0COC30`, `M0ALU30`, `CRACK`) and Addiction Severity Index
  subscales including legal (`LEG_SUB`) and psychiatric (`PSY_SUB`) problems

**Never commit this file, in any form.** Not the `.sas7bdat`, not a CSV of it, not an
extract, not a de-identified subset, not a "just the columns we model" version. A named
treatment site plus age in years plus gender plus race is a re-identification route on its
own, and the clinical content is about as sensitive as health data gets.

Do not reproduce the site names, the identifier column, or the variable dictionary in this
repository either. Describing the shape of the data is enough to explain why it cannot be
shared; enumerating it is not necessary and works against the point.

**This data is almost certainly under a data use agreement.** NIDA Collaborative Cocaine
Treatment Study data is distributed through NIDA Data Share and ICPSR under terms that
restrict redistribution. Before publishing anything beyond aggregate results, check the
agreement that governs this copy. If its terms are unknown, treat redistribution as
prohibited.

**Aggregate results are the publishable product.** Model output, least-squares means, test
statistics and plots of fitted values are fine. Anything that could return a row is not.

### The specific trap in the existing program

The source SAS program contains two `proc print` statements that would print 30
patient rows each. **Both are commented out**, and the executed output carries no patient
rows: the identifier column appears once in 83 pages, as a `PROC MIXED` Subject Effect
label. If either
is ever uncommented, the resulting output is not publishable. Check before committing any
new output, on every page, not just the first.

---

## 2. What can be published

Everything here is John Fisher's own work and carries no third-party copyright, unlike the
previous study.

| Item | Publish? |
|---|---|
| The SAS program | Yes, after the header, `title` and `LIBNAME` are cleaned. See below |
| The executed SAS output (83 pages) | Yes, verified aggregate-only. **Rename on copy**, see below |
| `John Fisher Analysis of Psychosocial Treatments.pdf` (23 pages) | Yes, his presentation |
| `#1 Analysis of Psychosocial Treatments.pptx` | Yes, the source deck |
| `finalcoke.sas7bdat` | **Never** |

### Name everything for the study, not for how it was produced

Refer to this work only as **Analysis of Psychosocial Treatments for Cocaine Dependence**.
No reference to a course, a course code, a final project or an assignment belongs anywhere
in this repository or on the site: not in the README, the About text, the social cards, any
page, the notebook, commit messages, or file names.

Several files in `../source/` carry such references in their names, and one carries it in
its text. Rename on the way in and check the contents:

| Source | Committed as |
|---|---|
| the SAS program | `sas/psychosocial_treatments_analysis.sas` |
| the executed SAS output PDF | `output/psychosocial_treatments_results.pdf` |
| the analysis presentation PDF | `docs/analysis_of_psychosocial_treatments.pdf` |
| the presentation deck | `docs/analysis_of_psychosocial_treatments.pptx` |
| the program-listing PDF | **not committed.** Redundant once the `.sas` is in the repo, and its text carries the reference |

Three edits are needed inside the SAS program itself, at the top:

- the header comment on line 2
- the `title` statement on line 3. This one matters most: a `title` prints on **every page
  of the output**. It is overridden before any output is produced in the current program,
  which is why the executed PDF is clean, but a re-run after any edit could surface it.
- the `LIBNAME` on line 10, which contains a WCU account identifier, resolves nowhere else,
  and ends in a directory named for the course. Parameterise it the way
  `fisher-measure-ai-nursing-study` did with `&datapath.`.

Before committing, grep the staged tree for the course code and for "final project". The
answer should be nothing.

Check the PDFs for the account identifier in page footers and in PDF metadata, not just in
body text. Both previous studies had it in exactly those places, and both needed the
metadata rewritten as well as the footers redacted.

The executed output and program-listing PDFs were printed from that desktop, so check them
for the account ID in page footers and in PDF metadata, not just in the body text. Both
previous studies had it in exactly those places.

---

## 3. The design

| | |
|---|---|
| Source | NIDA Collaborative Cocaine Treatment Study |
| Patients | 487, randomized |
| Arms | IDC+GDC, CT+GDC, SE+GDC, GDC |
| Timepoints | Monthly, 0 to 6; analysis focuses on months 3 and 6 |
| Outcome | `BEH_ARS`, Addiction Recovery Scale behaviour subscale |
| Covariate | `ps_BEH_ARS`, the baseline score |
| Moderators tested | `GENDER`, `RACE`, and their interactions with treatment |

IDC is individual drug counselling, CT cognitive therapy, SE supportive-expressive therapy,
and GDC group drug counselling, which every arm receives.

---

## 4. What the analysis found, and what to check

From the existing write-up. Verify each against the data before repeating it.

- **Month 3:** treatment affected the score (p = .0110); IDC+GDC was the main driver
  (p = .0038). The ANCOVA explained 34.3% of variance.
- **Month 6:** treatment no longer had an overall effect (p = .2580).
- **A gender interaction appears at month 6 but not month 3:** women in CT+GDC scored
  significantly lower (p = .0108 in the three-way model, about 9.8 points below reference).
- Gender and race main effects were not significant at either timepoint.
- The mixed-effects model across months 3 and 6 found an overall treatment difference
  (p = .0415).

Things worth establishing before any of this reaches a write-up:

- **The month 3 to month 6 reversal is the interesting result, and the fragile one.**
  A treatment effect that disappears and a subgroup effect that appears both need
  attention, not just reporting. Is the month 6 sample the same patients as month 3?
  Attrition in a six-month addiction trial is usually substantial and rarely random.
- **State the n at every timepoint.** The output shows N = 294 residuals at month 3 and
  N = 331 at month 6 against 487 randomized, which needs explaining. Differing n between
  timepoints is itself a finding.
- **Cross-sectional ANCOVA at two timepoints, plus a mixed model, plus two- and three-way
  interactions, plus slices and LS-means contrasts** is a large family of tests. The
  subgroup finding at month 6 emerged from that family. Either correct, or state plainly
  that subgroup results are exploratory and hypothesis-generating.
- **A three-way interaction on 487 patients split across four arms, two genders and two
  race categories** puts very few patients in some cells. Report the cell sizes alongside
  the LS means, or the reader cannot judge them.
- The write-up notes a normality violation at month 6 with a Box-Cox lambda of 1. Say what
  was concluded and why no transformation followed.
- `RACE` is coded Caucasian versus non-Caucasian. That is what the data supports, but it
  collapses distinct groups, and any finding by race should say so rather than imply more
  resolution than exists.

---

## 5. What this repository should publish

Following the shape of the previous two studies:

- **Overview** — the trial, the four arms, the outcome, and the headline result.
- **The analysis** — ANCOVA at both timepoints with effect sizes and intervals, the
  interaction models with cell sizes, the mixed model, assumption checks, and an explicit
  treatment of the multiplicity created by the subgroup analyses.
- **The code** — the SAS program with the path parameterised, and a Python notebook.
  **The notebook cannot embed the data.** Unlike the VR study, it will need either a
  synthetic dataset calibrated to published aggregates, or a documented path for a reader
  who has their own authorised copy.
- **The presentation** — the original deck, which is publishable as-is.

---

## Hard rules

- **Never push.** The author pushes with `bash scripts/push_to_github.sh "message"` and reviews
  before publishing. Commit freely; pushing is the author's.
- **Never `git commit --amend`, rebase, or rewrite history.** Always make a new follow-up commit.
  The author pushes out of band, so treat every existing commit as possibly published. Recovery
  without a force push: `git fetch`, `git reset --soft origin/main`, re-commit the delta.
- **No `Co-Authored-By` trailer** on commits.
- **On resume:** `git log --oneline -5` and confirm what is already pushed before changing anything.

<!-- If this repo is PUBLIC, say so here, and note anything that must never be committed. -->

---

## Layout

| Path | What it is |
|---|---|
| `index.html` | Entry point. |
| `scripts/push_to_github.sh` | Commit and push in one command. The author runs this. |
| `.github/workflows/deploy.yml` | Publishes to GitHub Pages on every push to `main`. |

The workspace **above** this repo (`../source/`, `../scratch/`) holds raw material and throwaway
work. It is deliberately outside git. Read from it freely; never commit from it.

<!-- Add rows as the project grows. Mark anything GENERATED so it never gets hand-edited. -->

---

## House style

<!-- Delete what does not apply. These are the rules that took the stats book 205 chapters to
     learn, and they transfer to most written deliverables. -->

- **American English.** If any spelling is deliberately non-standard (a function name, a data
  value, a proper noun), list it here so a later spelling pass does not "fix" it.
- **No prose em-dashes.** Use commas or parentheses.
- **Prose must read human, not AI.** Avoid precious superlatives, aphoristic one-liners, writerly
  meta-flourishes ("doubles as", "earn the right to"), cutesy filler adverbs, and stacked negative
  parallelism ("not X, it's Y"). Keep real idioms. Read the opening and closing paragraphs aloud
  in your head before committing.
- **Say what you actually found.** No claim in prose that has not been checked against real
  output. If a number is quoted, it came from a run, not from a draft.

---

## Build and validate

<!-- Fill in the exact commands. The point is that regenerating is ONE command, so a change is
     never a manual multi-step ritual that gets done differently each time. -->

```
build:     python3 scripts/build.py
validate:  python3 scripts/validate.py
```

**Validation checklist** — extend as the project grows:

```
0 broken local links
no prose em-dashes
no British spellings except the protected list above
every generated file has a source, and no generated file was hand-edited
```

---

## Traps

<!-- Start empty. Add one line every time something costs you more than ten minutes.
     This section is the most valuable part of the file after six months. -->

- _(nothing yet)_

---

## The site

`public/` is the only folder GitHub Pages serves. Everything else in the repo is
reachable through GitHub but is never on the site host. Do not change the workflow to
publish the repo root: that is how source material ends up on a public URL by accident.
After the first deploy, confirm it:

```
curl -s -o /dev/null -w "%{http_code}\n" https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments/CLAUDE.md   # expect 404
```

Pages must be enabled once by hand, with source **GitHub Actions**. See
`.github/PAGES-SETUP.md`. The workflow header records the two failure modes that cost
real time: never use "Re-run jobs" on a Pages workflow, and a wedged deployment blocks
every later one until it is cancelled.

`tools/build.sh` rebuilds generated pages. Keep build scripts in `tools/`, never in
`scratch/`: `scratch/` is throwaway and outside git, so anything that lives there makes
the site unreproducible.

Split the build so that stages needing uncommitted raw material write **aggregate**
intermediates into `tools/derived/`, and commit those. Then every page rebuilds on a
fresh checkout without the raw material ever being present.

## Look and feel

`public/assets/css/site.css` is the design system. Use its classes rather than adding
one-off styles: `.wrap`, `.kicker`, `.lede`, `.figures`, `.cards`, `.card`, `.note`,
`.scroll` + `table.stats`, `.codewrap`, `figure` + `.figbox`.

Charts are inline SVG built in `tools/chart.py`, not image files, so they follow the
reader's light or dark setting. **The palette is validated, not chosen by eye**: the
three series colours pass colorblind-separation and contrast checks against both
surfaces. Re-validate before substituting any colour.

Wide tables and charts scroll inside their own container. The page body must never
scroll horizontally; check at 375px before calling a page done.

Every page carries a full metadata block: canonical, description, Open Graph, Twitter
card, and image dimensions. Social cards are built from `assets/social/` at exactly
1200x627 (LinkedIn and Open Graph) and 1280x640 (the GitHub repo preview). If the card
dimensions change, update `og:image:width` and `og:image:height` in every page.

## Reporting, when the project involves data

- **Every number must come from executed output**, not from a draft or a recollection.
  Quote the run that produced it.
- **Report effect sizes and confidence intervals, not only p-values.**
- **State the n for every analysis**, including how many records survived each join or
  filter. Attrition is a result.
- **Many tests on many outcomes is a multiplicity problem.** Either correct, or say
  plainly that the tests are exploratory.
- **Anything randomised must be seeded**, and the seed recorded. A cross-validated
  estimate or a bootstrap interval changes if the split changes.
- **Cross-check anything important in a second tool.** Reimplementing a result
  independently catches errors that reading the code does not.
- **American English. No prose em-dashes.** Plain declarative sentences.

## If the project involves data about people

Raw data stays in `source/`, never in the repo. Before committing anything derived from
it, check the values, not just the column names. Identifiers hide in places the schema
does not advertise: free-text fields, PDF metadata, file paths, and document properties.
A black box drawn over text in a PDF is not redaction; the text stays underneath and
comes back out with copy-paste. `tools/redact_pdf.py` removes the text objects.

Scan every page of an output file, not just the first, and verify by extracting text
back out afterwards.
