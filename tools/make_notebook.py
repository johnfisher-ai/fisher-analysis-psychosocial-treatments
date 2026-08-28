"""Build the Colab notebook: the models in Python, on synthetic data.

The trial data is restricted patient-level clinical information and cannot be redistributed,
so the notebook simulates a dataset from this study's aggregate parameters. Every cell runs
with no setup, and a flag switches onto the real data for anyone with an authorised copy.

    derived/sim_params.json  ->  notebooks/psychosocial_treatments_analysis.ipynb
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paths import NOTEBOOKS, DERIVED
import nbformat as nbf

REPO = "https://github.com/johnfisher-ai/fisher-analysis-psychosocial-treatments"
SITE = "https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments"

def main():
    P = json.load(open(DERIVED / "sim_params.json"))
    A = json.load(open(DERIVED / "analysis.json"))
    nb = nbf.v4.new_notebook(); C = []
    md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
    co = lambda s: C.append(nbf.v4.new_code_cell(s))

    md(f"""# Psychosocial treatments for cocaine dependence: the models in Python

A runnable companion to the analysis of the **NIDA Collaborative Cocaine Treatment Study**.
{P['n_randomized']} patients randomized to four arms, compared on the Addiction Recovery
Scale behaviour subscale with ANCOVA adjusted for baseline.

> ### This notebook runs on synthetic data
> The trial data is restricted patient-level clinical information: per-patient identifiers,
> named treating institutions, psychiatric and substance-use measures. It cannot be
> redistributed and is **not** included here.
>
> Instead the notebook generates a dataset from the study's aggregate parameters, so the
> code paths are real and every cell runs. **The numbers it produces are simulated and are
> not the study's results.** The real figures are on the
> [analysis page]({SITE}/analysis.html). Part 1 shows how to point this at the real data.

Write-up: [{SITE}]({SITE}) &middot; Code: [{REPO}]({REPO})""")

    co("""import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from scipy import stats
import matplotlib.pyplot as plt
pd.set_option("display.width", 130)
print("ready")""")

    md("""## Part 1. Data

### 1a. Synthetic, from the study's aggregates

The generator reproduces the features the analysis turns on: four arms of realistic size, a
strong baseline-to-outcome relationship, arm effects of the observed magnitude, and
retention around two thirds by month 6.""")
    co(f"""PARAMS = {json.dumps(P, indent=1)}

def simulate(seed=20251209):
    rng = np.random.default_rng(seed)
    arms = list(PARAMS["arm_sizes"])
    rows = []
    pid = 0
    for arm in arms:
        for _ in range(PARAMS["arm_sizes"][arm]):
            pid += 1
            b = float(np.clip(rng.normal(PARAMS["baseline"]["mean"], PARAMS["baseline"]["sd"]),
                              PARAMS["baseline"]["lo"], PARAMS["baseline"]["hi"]))
            female = rng.random() < PARAMS["months"]["3"]["female"]
            noncauc = rng.random() < PARAMS["months"]["3"]["noncauc"]
            for m in (3, 6):
                pm = PARAMS["months"][str(m)]
                if rng.random() > pm["retention"][arm]:
                    continue                      # lost to follow-up at this month
                y = (pm["intercept"] + pm["slope"] * b + pm["arm_offsets"][arm]
                     + rng.normal(0, pm["resid_sd"]))
                rows.append(dict(PATIENT=pid, MONTH=m, arm=arm, ps_BEH_ARS=b,
                                 BEH_ARS=float(np.clip(y, 20, 80)),
                                 gender="Female" if female else "Male",
                                 race="Non-Caucasian" if noncauc else "Caucasian"))
    return pd.DataFrame(rows)

df = simulate()
print(f"simulated {{df.PATIENT.nunique()}} patients, {{len(df)}} patient-month rows")
for m in (3, 6):
    print(f"  month {{m}}: n={{(df.MONTH==m).sum()}}")
df.head()""")

    md("""### 1b. Using the real trial data instead

Set the flag only if you hold an authorised copy under the agreement that governs it.""")
    co("""USE_REAL_DATA = False
REAL_PATH = "finalcoke.sas7bdat"

ARMS = {1: "IDC+GDC", 2: "CT+GDC", 3: "SE+GDC", 4: "GDC"}
if USE_REAL_DATA:
    raw = pd.read_sas(REAL_PATH, format="sas7bdat", encoding="latin-1")
    df = raw.assign(arm=raw.TX_COND.map(ARMS),
                    gender=raw.GENDER.map({0: "Male", 1: "Female"}),
                    race=raw.RACE.map({0: "Caucasian", 1: "Non-Caucasian"}))
    df = df[["PATNO", "MONTH", "arm", "gender", "race", "BEH_ARS", "ps_BEH_ARS"]]
    df = df.rename(columns={"PATNO": "PATIENT"})
    print("loaded the real trial data")
else:
    print("using synthetic data (set USE_REAL_DATA = True with an authorised copy)")""")

    md("""## Part 2. Who is in each analysis

An ANCOVA silently drops any patient missing the outcome or the covariate. In a six-month
addiction trial that is a large fraction, so count it before modelling anything.""")
    co("""def timepoint(d, month):
    return d[d.MONTH == month].dropna(subset=["BEH_ARS", "ps_BEH_ARS", "arm"]).copy()

randomized = df.PATIENT.nunique()
for m in (3, 6):
    d = timepoint(df, m)
    print(f"month {m}: {len(d)} of {randomized} randomized ({100*len(d)/randomized:.0f}%)")
    print(d.groupby("arm").size().to_frame("analysed").T.to_string(), "\\n")

# is the loss even across arms?
base = df.drop_duplicates("PATIENT")
for m in (3, 6):
    d = timepoint(df, m)
    tab = np.array([[(d.arm == a).sum(), (base.arm == a).sum() - (d.arm == a).sum()]
                    for a in sorted(base.arm.unique())])
    chi2, p, _, _ = stats.chi2_contingency(tab)
    print(f"month {m}: retention differs by arm?  chi2={chi2:.2f}  p={p:.3f}")""")

    md("""## Part 3. The primary comparison

ANCOVA: outcome on arm, adjusted for the patient's own baseline. Group drug counselling
alone is the reference, so each coefficient is what adding that individual therapy is worth.""")
    co("""REF = "GDC"

def ancova(d):
    return smf.ols(f"BEH_ARS ~ C(arm, Treatment('{REF}')) + ps_BEH_ARS", data=d).fit()

for m in (3, 6):
    d = timepoint(df, m); f = ancova(d)
    tab = anova_lm(f, typ=2)
    print(f"=== month {m} (n={len(d)}) ===")
    print(f"  R2={f.rsquared:.3f}  F={f.fvalue:.2f}  model p={f.f_pvalue:.3g}")
    print(f"  treatment p={tab.loc[f\"C(arm, Treatment('{REF}'))\", 'PR(>F)']:.4f}"
          f"   baseline p={tab.loc['ps_BEH_ARS','PR(>F)']:.3g}")
    ci = f.conf_int()
    for k in f.params.index:
        if k.startswith("C(arm"):
            print(f"    {k.split('T.')[-1].rstrip(']'):9s} vs {REF}: "
                  f"{f.params[k]:+6.2f}  [{ci.loc[k,0]:6.2f}, {ci.loc[k,1]:6.2f}]  p={f.pvalues[k]:.4f}")
    print()""")

    md("""## Part 3b. Look at the distributions first

A model summarises. Before trusting the summary, see the spread. Wide, overlapping
distributions mean any treatment effect is a shift in the middle of noisy data rather than a
separation of groups.""")
    co("""fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for ax, m in zip(axes, (3, 6)):
    d = timepoint(df, m)
    order = ["IDC+GDC", "CT+GDC", "SE+GDC", "GDC"]
    ax.boxplot([d[d.arm == a].BEH_ARS.values for a in order], showmeans=True)\n    ax.set_xticks(range(1, len(order) + 1)); ax.set_xticklabels(order, fontsize=8)
    ax.set_title(f"Month {m}"); ax.grid(axis="y", alpha=.3)
axes[0].set_ylabel("BEH_ARS")
plt.tight_layout(); plt.show()

for m in (3, 6):
    d = timepoint(df, m)
    print(f"month {m}:")
    print(d.groupby("arm").BEH_ARS.agg(["count", "mean", "std", "median", "min", "max"]).round(2))\n    print()""")

    md("""## Part 4. Assumptions, tested on the right model

An assumption belongs to the model you report. Testing residuals from a *different* model,
for example one without the covariate, can show a violation the reported model does not have,
or hide one it does. Both are computed here so the difference is visible.""")
    co("""for m in (3, 6):
    d = timepoint(df, m)
    with_cov = ancova(d)
    no_cov = smf.ols("BEH_ARS ~ C(arm)", data=d).fit()
    print(f"month {m}:")
    print(f"  residuals of the reported ANCOVA      Shapiro-Wilk p = {stats.shapiro(with_cov.resid).pvalue:.4f}")
    print(f"  residuals of the model without covar  Shapiro-Wilk p = {stats.shapiro(no_cov.resid).pvalue:.4f}")
    groups = [g.BEH_ARS.values for _, g in d.groupby("arm")]
    print(f"  Levene (equal variance across arms)   p = {stats.levene(*groups, center='median').pvalue:.3f}\\n")""")

    md("""## Part 5. Subgroups, with their denominators

Interaction models ask whether treatment effects differ by gender and race. They also split
the sample into many small cells. **Always print the cell sizes next to the estimates**: a
large adjusted difference between two cells of ten patients is not a finding.""")
    co("""m = 6
d = timepoint(df, m).dropna(subset=["gender", "race"])
three = smf.ols(f"BEH_ARS ~ C(arm, Treatment('{REF}'))*C(gender)*C(race) + ps_BEH_ARS", data=d).fit()
print(f"three-way model: R2={three.rsquared:.3f}  p={three.f_pvalue:.3g}  n={len(d)}\\n")

grid = [(a, g, r) for a in sorted(d.arm.unique())
                  for g in sorted(d.gender.unique())
                  for r in sorted(d.race.unique())]
rows = []
for a, g, r in grid:
    X = pd.DataFrame({"arm": [a], "gender": [g], "race": [r],
                      "ps_BEH_ARS": [d.ps_BEH_ARS.mean()]})
    pr = three.get_prediction(X).summary_frame(alpha=.05)
    rows.append(dict(arm=a, gender=g, race=r,
                     n=int(((d.arm==a)&(d.gender==g)&(d.race==r)).sum()),
                     adjusted_mean=round(pr["mean"][0], 2),
                     lcl=round(pr["mean_ci_lower"][0], 2), ucl=round(pr["mean_ci_upper"][0], 2)))
cells = pd.DataFrame(rows).sort_values("adjusted_mean", ascending=False)
print(f"cells: {len(cells)}   smallest: {cells.n.min()}   under 10 patients: {(cells.n < 10).sum()}\\n")
cells""")

    co("""fig, ax = plt.subplots(figsize=(9, 5))
c = cells.sort_values("adjusted_mean")
y = np.arange(len(c))
ax.errorbar(c.adjusted_mean, y, xerr=[c.adjusted_mean-c.lcl, c.ucl-c.adjusted_mean],
            fmt="o", color="#2a78d6", capsize=3)
ax.set_yticks(y)
ax.set_yticklabels([f"{r.arm} {r.gender[:1]} {r.race[:9]} (n={r.n})" for r in c.itertuples()], fontsize=8)
ax.set_xlabel("adjusted behaviour score"); ax.set_title("Every subgroup cell, with its interval")
plt.tight_layout(); plt.show()""")

    md("""## Part 6. Before recommending anything from a subgroup

The original analysis concluded with a recommendation to assign non-Caucasian women to
IDC+GDC. The cell comparison behind it is real, but the comparison a treatment decision
needs is against **standard care**, not against the worst-performing arm. Print all four.""")
    co("""m = 6
d = timepoint(df, m).dropna(subset=["gender", "race"])
three = smf.ols(f"BEH_ARS ~ C(arm, Treatment('{REF}'))*C(gender)*C(race) + ps_BEH_ARS", data=d).fit()

print("Non-Caucasian women at month 6, every arm:\\n")
for arm in ["IDC+GDC", "SE+GDC", "GDC", "CT+GDC"]:
    X = pd.DataFrame({"arm": [arm], "gender": ["Female"], "race": ["Non-Caucasian"],
                      "ps_BEH_ARS": [d.ps_BEH_ARS.mean()]})
    pr = three.get_prediction(X).summary_frame(alpha=.05)
    n = int(((d.arm == arm) & (d.gender == "Female") & (d.race == "Non-Caucasian")).sum())
    tag = "  <- standard care" if arm == "GDC" else ""
    print(f"  {arm:9s} n={n:2d}  adjusted mean {pr['mean'][0]:5.2f}  "
          f"95% CI [{pr['mean_ci_lower'][0]:5.2f}, {pr['mean_ci_upper'][0]:5.2f}]{tag}")

print("\\nAsk two questions of any subgroup recommendation:")
print("  1. Does it beat STANDARD CARE, or only the worst alternative?")
print("  2. How many patients are in each cell being compared?")""")

    md(f"""## What the real analysis found

On the real data, the models reproduce the published figures exactly, and the site adds the
checks above. Two things are worth carrying away, and neither is visible from a p-value:

- Only about two thirds of randomized patients reach each cross-section, so the month 3 to
  month 6 comparison is partly a comparison of different groups.
- The largest subgroup gap at month 6 spans {A['interactions'][1]['ls_gap']:.1f} points but
  rests on {A['interactions'][1]['ls_high']['n']} and {A['interactions'][1]['ls_low']['n']}
  patients, selected as the extremes of {A['interactions'][1]['n_cells']} cells.

Full write-up: [{SITE}/analysis.html]({SITE}/analysis.html)""")

    nb["cells"] = C
    nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                      "language_info": {"name": "python", "version": "3.11"},
                      "colab": {"provenance": [], "toc_visible": True}}
    NOTEBOOKS.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(NOTEBOOKS / "psychosocial_treatments_analysis.ipynb"))
    print(f"  cells: {len(C)}  ->  notebooks/psychosocial_treatments_analysis.ipynb")

if __name__ == "__main__":
    main()
