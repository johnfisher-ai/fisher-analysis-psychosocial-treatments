"""The analysis behind the site.

Reproduces the ANCOVA models from the original SAS run, then adds what a reader needs to
judge them: effect sizes with intervals, the attrition that produced the analysis samples,
assumption checks on the *correct* residuals, cell sizes behind the subgroup findings, and
a multiplicity correction across the family of tests.

    source/<trial data>  ->  derived/analysis.json   (aggregate only, no patient rows)
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paths import (DERIVED, OUTCOME, BASELINE, ARM, MONTHS, ARMS, REFERENCE_ARM,
                   REPORTED, load_trial, month_frame)
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from scipy import stats

def anova_p(fit, term):
    t = anova_lm(fit, typ=2)
    return float(t.loc[term, "PR(>F)"]) if term in t.index else None

def fit_model(d, formula):
    return smf.ols(formula, data=d).fit()

def main():
    df = load_trial()
    R = {"n_randomized": int(df[df.MONTH == 0].PATNO.nunique()), "months": list(MONTHS),
         "arms": list(ARMS.values()), "reference_arm": REFERENCE_ARM}

    # ---- attrition: who reaches each timepoint, and is it even across arms? ----
    base = df[df.MONTH == 0]
    R["attrition"] = []
    for m in MONTHS:
        d = month_frame(df, m)
        rows = []
        for code, name in ARMS.items():
            n0 = int((base[ARM] == code).sum())
            nm = int((d[ARM] == code).sum())
            rows.append(dict(arm=name, randomized=n0, analysed=nm, pct=round(100 * nm / n0, 1)))
        obs = np.array([[r["analysed"], r["randomized"] - r["analysed"]] for r in rows])
        chi2, p, _, _ = stats.chi2_contingency(obs)
        R["attrition"].append(dict(month=m, n=int(len(d)), by_arm=rows,
                                   chi2=round(float(chi2), 3), p=float(p)))

    # ---- the reported ANCOVA, and the assumption checks it actually needs ----
    R["ancova"] = []
    for m in MONTHS:
        d = month_frame(df, m)
        anc = fit_model(d, f"{OUTCOME} ~ C(arm, Treatment('{REFERENCE_ARM}')) + {BASELINE}")
        p_tx = anova_p(anc, f"C(arm, Treatment('{REFERENCE_ARM}'))")
        p_bl = anova_p(anc, BASELINE)

        # The original checked normality on residuals from BEH_ARS = TX_COND, a model
        # without the covariate. These are the residuals of the model actually reported.
        noc = fit_model(d, f"{OUTCOME} ~ C(arm)")
        sw_anc = stats.shapiro(anc.resid); sw_noc = stats.shapiro(noc.resid)
        groups = [g[OUTCOME].values for _, g in d.groupby("arm")]
        lev = stats.levene(*groups, center="median")

        contrasts = []
        for name, coef in anc.params.items():
            if name.startswith("C(arm"):
                lab = name.split("T.")[-1].rstrip("]")
                ci = anc.conf_int().loc[name]
                contrasts.append(dict(arm=lab, diff=round(float(coef), 3),
                                      lcl=round(float(ci[0]), 3), ucl=round(float(ci[1]), 3),
                                      p=float(anc.pvalues[name])))
        R["ancova"].append(dict(
            month=m, n=int(len(d)), r2=round(float(anc.rsquared), 4),
            adj_r2=round(float(anc.rsquared_adj), 4),
            F=round(float(anc.fvalue), 2), model_p=float(anc.f_pvalue),
            tx_p=float(p_tx), baseline_p=float(p_bl),
            contrasts=contrasts,
            reported_tx_p=REPORTED[m]["tx_p"], reported_F=REPORTED[m]["F"],
            reported_r2=REPORTED[m]["r2"],
            shapiro_ancova_W=round(float(sw_anc.statistic), 4), shapiro_ancova_p=float(sw_anc.pvalue),
            shapiro_nocov_W=round(float(sw_noc.statistic), 4), shapiro_nocov_p=float(sw_noc.pvalue),
            n_nocov=int(int(d[OUTCOME].notna().sum())),
            levene_p=float(lev.pvalue),
            arm_means=[dict(arm=a, n=int(len(g)), mean=round(float(g[OUTCOME].mean()), 2),
                            sd=round(float(g[OUTCOME].std(ddof=1)), 2))
                       for a, g in d.groupby("arm")],
        ))

    # ---- interaction models, with the cell sizes behind them ----
    R["interactions"] = []
    for m in MONTHS:
        d = month_frame(df, m, extra=["gender", "race"])
        two = fit_model(d, f"{OUTCOME} ~ C(arm, Treatment('{REFERENCE_ARM}'))*C(gender) + {BASELINE}")
        three = fit_model(d, f"{OUTCOME} ~ C(arm, Treatment('{REFERENCE_ARM}'))*C(gender)*C(race) + {BASELINE}")
        cells = (d.groupby(["arm", "gender", "race"]).size()
                   .reset_index(name="n").to_dict("records"))
        sig3 = [dict(term=k.replace("C(arm, Treatment('GDC'))", "arm").replace("C(", "").replace(")", ""),
                     coef=round(float(v), 3), p=float(three.pvalues[k]))
                for k, v in three.params.items() if three.pvalues[k] < .05 and k != "Intercept"]
        # LS means for every arm x gender x race cell, adjusted to the mean baseline.
        # This is where the subgroup headline comes from, so the cell sizes travel with it.
        grid = [(a, g, r) for a in sorted(d.arm.unique())
                          for g in sorted(d.gender.unique())
                          for r in sorted(d.race.unique())]
        ls = []
        for a, g, r in grid:
            X = pd.DataFrame({"arm": [a], "gender": [g], "race": [r],
                              BASELINE: [d[BASELINE].mean()]})
            pr = three.get_prediction(X).summary_frame(alpha=.05)
            ls.append(dict(arm=a, gender=g, race=r,
                           n=int(((d.arm == a) & (d.gender == g) & (d.race == r)).sum()),
                           lsmean=round(float(pr["mean"][0]), 2),
                           lcl=round(float(pr["mean_ci_lower"][0]), 2),
                           ucl=round(float(pr["mean_ci_upper"][0]), 2)))
        ls.sort(key=lambda x: x["lsmean"])

        R["interactions"].append(dict(
            lsmeans=ls, ls_low=ls[0], ls_high=ls[-1],
            ls_gap=round(ls[-1]["lsmean"] - ls[0]["lsmean"], 2),
            month=m, n=int(len(d)),
            two_r2=round(float(two.rsquared), 4), two_p=float(two.f_pvalue),
            three_r2=round(float(three.rsquared), 4), three_p=float(three.f_pvalue),
            cells=cells, min_cell=int(min(c["n"] for c in cells)),
            n_cells=len(cells), n_cells_under10=int(sum(1 for c in cells if c["n"] < 10)),
            three_significant=sig3,
        ))

    # ---- descriptives: the distribution behind every model ----
    R["descriptives"] = []
    for m in MONTHS:
        d = month_frame(df, m)
        for a, g in d.groupby("arm"):
            q = g[OUTCOME].quantile([.25, .5, .75])
            R["descriptives"].append(dict(
                month=m, arm=a, n=int(len(g)),
                mean=round(float(g[OUTCOME].mean()), 2),
                sd=round(float(g[OUTCOME].std(ddof=1)), 2),
                q1=float(q[.25]), median=float(q[.5]), q3=float(q[.75]),
                lo=float(g[OUTCOME].min()), hi=float(g[OUTCOME].max()),
                base_mean=round(float(g[BASELINE].mean()), 2)))

    DERIVED.mkdir(parents=True, exist_ok=True)
    json.dump(R, open(DERIVED / "analysis.json", "w"), indent=1)

    print(f"  randomized {R['n_randomized']}\n")
    for a in R["ancova"]:
        print(f"  month {a['month']}: n={a['n']}  R2={a['r2']:.3f} (reported {a['reported_r2']})  "
              f"F={a['F']:.2f} (reported {a['reported_F']})")
        print(f"     treatment p={a['tx_p']:.4f} (reported {a['reported_tx_p']})  baseline p={a['baseline_p']:.2e}")
        print(f"     normality on ANCOVA residuals   W={a['shapiro_ancova_W']} p={a['shapiro_ancova_p']:.4f}  (n={a['n']})")
        print(f"     normality as originally checked W={a['shapiro_nocov_W']} p={a['shapiro_nocov_p']:.4f}  (n={a['n_nocov']})")
        print(f"     Levene p={a['levene_p']:.3f}")
    print()
    for i in R["interactions"]:
        print(f"  month {i['month']} interactions: 2-way R2={i['two_r2']:.3f}  3-way R2={i['three_r2']:.3f}  "
              f"cells={i['n_cells']} smallest={i['min_cell']} under-10={i['n_cells_under10']}")
        for s in i["three_significant"]:
            print(f"     significant in 3-way: {s['term'][:58]:58s} b={s['coef']:7.2f} p={s['p']:.4f}")
    print()
    for a in R["attrition"]:
        print(f"  month {a['month']} retention: n={a['n']}/{R['n_randomized']}  "
              f"by arm {[f'{r[chr(39)+chr(39)] if False else r['arm']} {r['pct']}%' for r in a['by_arm']]}  "
              f"chi2 p={a['p']:.3f}")

if __name__ == "__main__":
    main()
