"""Site charts, as inline SVG so they follow the reader's light/dark setting.

    derived/analysis.json  ->  derived/f1..f4.svg
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paths import DERIVED
import chart
from chart import T, esc

A = json.load(open(DERIVED / "analysis.json"))
M3 = next(a for a in A["ancova"] if a["month"] == 3)
M6 = next(a for a in A["ancova"] if a["month"] == 6)

def fig_arms():
    """Adjusted difference from the reference arm, both timepoints."""
    rows = []
    for a, tag in ((M3, "Month 3"), (M6, "Month 6")):
        first = True
        for c in sorted(a["contrasts"], key=lambda c: -c["diff"]):
            rows.append((f"{tag}   {c['arm']}" if first else f"          {c['arm']}",
                         c["diff"], c["lcl"], c["ucl"], first))
            first = False
    return chart.forest(rows, "Treatment effect against group drug counselling alone",
        "Adjusted difference in behaviour score with 95% interval. Zero means no difference from GDC.",
        "Difference from GDC (scale points)", -7, 7,
        [(-6, "-6"), (-3, "-3"), (0, "0"), (3, "+3"), (6, "+6")], ref=0,
        accent_marks=False, W=800, L=250, ROW=27)

def fig_attrition():
    W, H, L, R, TOP, ROW = 800, 250, 190, 150, 62, 30
    s = [f'<svg class="fig" viewBox="0 0 {W} {H}" role="img" aria-label="Retention by arm">',
         T(0, 16, "How many randomized patients reach each analysis", "ttl"),
         T(0, 33, f"Of {A['n_randomized']} randomized. Bars show the share with a usable score at that month.", "sub"),
         f'<rect x="{W-140}" y="7" width="10" height="10" rx="2" class="m1f"/>{T(W-126,16,"Month 3","leg")}',
         f'<rect x="{W-62}" y="7" width="10" height="10" rx="2" class="m2f"/>{T(W-48,16,"Month 6","leg")}']
    x0, x1 = L, W - R
    by = {a["month"]: {r["arm"]: r for r in a["by_arm"]} for a in A["attrition"]}
    for i, arm in enumerate(A["arms"]):
        y = TOP + i * ROW
        s.append(T(L - 14, y + 4, arm, "lab", "end"))
        for j, (m, cls) in enumerate(((3, "m1f"), (6, "m2f"))):
            r = by[m][arm]
            w = (r["pct"] / 100) * (x1 - x0)
            yy = y - 9 + j * 10
            s.append(f'<rect class="{cls}" x="{x0}" y="{yy}" width="{w:.1f}" height="8" rx="2"/>')
            s.append(T(x0 + w + 8, yy + 7, f'{r["pct"]:.0f}%  ({r["analysed"]}/{r["randomized"]})', "val"))
    s.append(f'<line class="axis" x1="{x0}" y1="{TOP-16}" x2="{x0}" y2="{TOP+ROW*len(A["arms"])-16}"/>')
    return "\n".join(s) + "\n</svg>"

def fig_lsmeans():
    i6 = next(x for x in A["interactions"] if x["month"] == 6)
    # Abbreviate deliberately rather than slicing: a truncated word reads as a typo.
    SHORT = {"Caucasian": "Cauc.", "Non-Caucasian": "Non-Cauc."}
    rows = [(f"{c['arm']}  {c['gender'][:1]}  {SHORT.get(c['race'], c['race'])}  n={c['n']}",
             c["lsmean"], c["lcl"], c["ucl"], False) for c in i6["lsmeans"]]
    return chart.forest(rows,
        "Every subgroup at month 6, with the patients behind it",
        "Adjusted means for all 16 arm x gender x race cells. Intervals widen as cells shrink.",
        "Adjusted behaviour score", 36, 62,
        [(40, "40"), (45, "45"), (50, "50"), (55, "55"), (60, "60")], ref=None,
        accent_marks=False, W=820, L=300, ROW=24)

def fig_normality():
    W, H, L, R, TOP, ROW = 800, 210, 300, 130, 66, 34
    s = [f'<svg class="fig" viewBox="0 0 {W} {H}" role="img" aria-label="Normality test by model">',
         T(0, 16, "Which residuals were tested for normality", "ttl"),
         T(0, 33, "Shapiro-Wilk p. Below .05 the test rejects normality. Higher is better.", "sub")]
    x0, x1 = L, W - R
    X = lambda p: x0 + min(p, 0.6) / 0.6 * (x1 - x0)
    items = [("Month 3, model without the covariate", M3["shapiro_nocov_p"], "m2f"),
             ("Month 3, the reported ANCOVA", M3["shapiro_ancova_p"], "m1f"),
             ("Month 6, model without the covariate", M6["shapiro_nocov_p"], "m2f"),
             ("Month 6, the reported ANCOVA", M6["shapiro_ancova_p"], "m1f")]
    for i, (lab, p, cls) in enumerate(items):
        y = TOP + i * ROW
        s.append(T(L - 14, y + 4, lab, "lab", "end"))
        s.append(f'<rect class="{cls}" x="{x0}" y="{y-8}" width="{max(X(p)-x0,2):.1f}" height="16" rx="3"/>')
        s.append(T(X(p) + 9, y + 4, f'p = {p:.4f}' + ("   rejects" if p < .05 else ""), "val"))
    gx = X(.05)
    s.append(f'<line class="zero" x1="{gx:.1f}" y1="{TOP-16}" x2="{gx:.1f}" y2="{TOP+ROW*len(items)-20}"/>')
    s.append(T(gx, TOP - 22, ".05", "ax", "middle"))
    return "\n".join(s) + "\n</svg>"

def fig_boxes():
    """Box plots of the outcome by arm at both timepoints, the descriptive view."""
    D = A["descriptives"]
    W, H = 800, 330
    L, R_, TOP, B = 60, 24, 66, 58
    lo, hi = 20, 72
    x0, x1, y0, y1 = L, W - R_, H - B, TOP
    Y = lambda v: y0 - (v - lo) / (hi - lo) * (y0 - y1)
    arms = ["IDC+GDC", "CT+GDC", "SE+GDC", "GDC"]
    slot = (x1 - x0) / len(arms)
    s = [f'<svg class="fig" viewBox="0 0 {W} {H}" role="img" aria-label="Outcome distribution by arm and month">',
         T(0, 16, "Behaviour score by arm, at both timepoints", "ttl"),
         T(0, 33, "Box shows the middle half, line the median, diamond the mean, whiskers the range.", "sub"),
         f'<rect x="{x1-118}" y="7" width="10" height="10" rx="2" class="m1f"/>{T(x1-104,16,"Month 3","leg")}',
         f'<rect x="{x1-52}" y="7" width="10" height="10" rx="2" class="m2f"/>{T(x1-38,16,"Month 6","leg")}']
    for v in range(20, 73, 10):
        s.append(f'<line class="grid" x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}"/>')
        s.append(T(x0 - 8, Y(v) + 4, v, "ax", "end"))
    for i, arm in enumerate(arms):
        cx = x0 + i * slot + slot / 2
        s.append(T(cx, y0 + 20, arm, "ax", "middle"))
        n3 = next(x for x in D if x["month"] == 3 and x["arm"] == arm)["n"]
        n6 = next(x for x in D if x["month"] == 6 and x["arm"] == arm)["n"]
        s.append(T(cx, y0 + 35, f"n = {n3} / {n6}", "ax", "middle"))
        for j, (m, cls) in enumerate(((3, "m1f"), (6, "m2f"))):
            r = next(x for x in D if x["month"] == m and x["arm"] == arm)
            bx = cx - 26 + j * 28
            s.append(f'<line class="axis" x1="{bx+9:.1f}" y1="{Y(r["lo"]):.1f}" x2="{bx+9:.1f}" y2="{Y(r["hi"]):.1f}"/>')
            s.append(f'<rect class="{cls}" x="{bx:.1f}" y="{Y(r["q3"]):.1f}" width="18" '
                     f'height="{Y(r["q1"])-Y(r["q3"]):.1f}" rx="2" opacity="0.85"/>')
            # median in the page background colour so it reads against the filled box
            s.append(f'<line x1="{bx:.1f}" y1="{Y(r["median"]):.1f}" x2="{bx+18:.1f}" '
                     f'y2="{Y(r["median"]):.1f}" stroke="var(--bg)" stroke-width="2"/>')
            s.append(f'<circle cx="{bx+9:.1f}" cy="{Y(r["mean"]):.1f}" r="3.2" class="m3"/>')
    s.append(f'<line class="axis" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}"/>')
    s.append(T(14, (y0 + y1) / 2, "", "ax", "middle"))
    s.append(f'<text class="ax" transform="rotate(-90 16 {(y0+y1)/2:.0f})" x="16" y="{(y0+y1)/2:.0f}" text-anchor="middle">Behaviour score</text>')
    return "\n".join(s) + "\n</svg>"

if __name__ == "__main__":
    for n, fn in [("f1", fig_arms), ("f2", fig_attrition), ("f3", fig_lsmeans), ("f4", fig_normality), ("f5", fig_boxes)]:
        svg = fn(); (DERIVED / f"{n}.svg").write_text(svg)
        print(f"  {n}.svg  {len(svg):6d} chars")
