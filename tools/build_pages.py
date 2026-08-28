import sys, json, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from paths import DERIVED, TEMPLATES, PUBLIC, SITE, BASE_URL, ARMS
from sashl import highlight
e = html.escape

A = json.load(open(DERIVED / "analysis.json"))
F = {n: (DERIVED / f"{n}.svg").read_text() for n in ["f1","f2","f3","f4","f5"]}
REPO = "https://github.com/johnfisher-ai/fisher-analysis-psychosocial-treatments"
M3 = next(a for a in A["ancova"] if a["month"] == 3)
M6 = next(a for a in A["ancova"] if a["month"] == 6)
I3 = next(i for i in A["interactions"] if i["month"] == 3)
I6 = next(i for i in A["interactions"] if i["month"] == 6)

def p(v): return "&lt;.0001" if v < 1e-4 else f"{v:.4f}".lstrip("0")

NAV = [("./","Overview"),("analysis.html","The analysis"),("code.html","The code"),
       ("writeup.html","The write-up"),(REPO,"Repository")]
def nav(cur):
    return "\n".join(f'    <a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{l}</a>' for h,l in NAV)

def meta(title, desc, path):
    url = f"{BASE_URL}/{path}" if path else f"{BASE_URL}/"
    img = f"{BASE_URL}/assets/img/social-card.png"
    return f'''<link rel="canonical" href="{url}">
<meta name="author" content="John Fisher">
<meta name="theme-color" content="#2f5d94">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Psychosocial Treatments for Cocaine Dependence">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="Analysis of psychosocial treatments for cocaine dependence. Four arms, 487 patients randomized, ANCOVA at months 3 and 6.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{img}">'''

def ancova_rows():
    out = ""
    for a in (M3, M6):
        out += (f'<tr class="tag-row"><td class="item"><strong>Month {a["month"]}</strong></td>'
                f'<td class="num">{a["n"]}</td><td class="num">{a["r2"]:.3f}</td>'
                f'<td class="num">{a["F"]:.2f}</td><td class="num">{p(a["model_p"])}</td>'
                f'<td class="num">{p(a["tx_p"])}</td><td class="num">{p(a["baseline_p"])}</td></tr>')
        for c in sorted(a["contrasts"], key=lambda c: -c["diff"]):
            out += (f'<tr><td class="item">&nbsp;&nbsp;{e(c["arm"])} vs GDC</td><td class="num"></td>'
                    f'<td class="num" colspan="2">{c["diff"]:+.2f}</td>'
                    f'<td class="num">{c["lcl"]:.2f} to {c["ucl"]:.2f}</td>'
                    f'<td class="num">{p(c["p"])}</td><td class="num"></td></tr>')
    return out

def attrition_rows():
    by = {a["month"]: {r["arm"]: r for r in a["by_arm"]} for a in A["attrition"]}
    out = ""
    for arm in A["arms"]:
        r3, r6 = by[3][arm], by[6][arm]
        out += (f'<tr><td class="item">{e(arm)}</td><td class="num">{r3["randomized"]}</td>'
                f'<td class="num">{r3["analysed"]}</td><td class="num">{r3["pct"]:.0f}%</td>'
                f'<td class="num">{r6["analysed"]}</td><td class="num">{r6["pct"]:.0f}%</td></tr>')
    return out

def ls_rows():
    out = ""
    for c in reversed(I6["lsmeans"]):
        flag = ' class="tag-row"' if c["n"] < 12 else ""
        out += (f'<tr{flag}><td class="item">{e(c["arm"])}</td><td>{e(c["gender"])}</td>'
                f'<td>{e(c["race"])}</td><td class="num">{c["n"]}</td>'
                f'<td class="num">{c["lsmean"]:.2f}</td>'
                f'<td class="num">{c["lcl"]:.2f} to {c["ucl"]:.2f}</td></tr>')
    return out

def desc_rows():
    out = ""
    for m in (3, 6):
        for r in [d for d in A["descriptives"] if d["month"] == m]:
            out += (f'<tr><td class="num">{m}</td><td class="item">{e(r["arm"])}</td>'
                    f'<td class="num">{r["n"]}</td><td class="num">{r["mean"]:.2f}</td>'
                    f'<td class="num">{r["sd"]:.2f}</td><td class="num">{r["median"]:.0f}</td>'
                    f'<td class="num">{r["q1"]:.0f} to {r["q3"]:.0f}</td>'
                    f'<td class="num">{r["lo"]:.0f} to {r["hi"]:.0f}</td></tr>')
    return out

def ncf_rows():
    """The non-Caucasian female cells at month 6: the basis of the recommendation."""
    cells = {(c["arm"], c["gender"], c["race"]): c for c in I6["lsmeans"]}
    out = ""
    for arm in ["IDC+GDC", "SE+GDC", "GDC", "CT+GDC"]:
        c = cells[(arm, "Female", "Non-Caucasian")]
        tag = ' class="tag-row"' if arm in ("IDC+GDC", "GDC") else ""
        out += (f'<tr{tag}><td class="item">{e(arm)}{" (standard care)" if arm=="GDC" else ""}</td>'
                f'<td class="num">{c["n"]}</td><td class="num">{c["lsmean"]:.2f}</td>'
                f'<td class="num">{c["lcl"]:.2f} to {c["ucl"]:.2f}</td></tr>')
    return out

CTX = dict(
    f1=F["f1"], f2=F["f2"], f3=F["f3"], f4=F["f4"], f5=F["f5"],
    n_rand=A["n_randomized"], repo=REPO,
    ancova_rows=ancova_rows(), attrition_rows=attrition_rows(), ls_rows=ls_rows(),
    desc_rows=desc_rows(), ncf_rows=ncf_rows(),
    m3_n=M3["n"], m3_r2=f'{M3["r2"]:.3f}', m3_F=f'{M3["F"]:.2f}', m3_txp=p(M3["tx_p"]),
    m6_n=M6["n"], m6_r2=f'{M6["r2"]:.3f}', m6_F=f'{M6["F"]:.2f}', m6_txp=p(M6["tx_p"]),
    m3_pct=f'{100*M3["n"]/A["n_randomized"]:.0f}', m6_pct=f'{100*M6["n"]/A["n_randomized"]:.0f}',
    att3_p=f'{A["attrition"][0]["p"]:.2f}'.lstrip("0"), att6_p=f'{A["attrition"][1]["p"]:.2f}'.lstrip("0"),
    m3_sw_anc=f'{M3["shapiro_ancova_p"]:.4f}'.lstrip("0"), m3_sw_noc=f'{M3["shapiro_nocov_p"]:.4f}'.lstrip("0"),
    m6_sw_anc=f'{M6["shapiro_ancova_p"]:.4f}'.lstrip("0"), m6_sw_noc=f'{M6["shapiro_nocov_p"]:.4f}'.lstrip("0"),
    m3_lev=f'{M3["levene_p"]:.2f}'.lstrip("0"), m6_lev=f'{M6["levene_p"]:.2f}'.lstrip("0"),
    ls_hi_arm=I6["ls_high"]["arm"], ls_hi=f'{I6["ls_high"]["lsmean"]:.2f}', ls_hi_n=I6["ls_high"]["n"],
    ls_lo_arm=I6["ls_low"]["arm"], ls_lo=f'{I6["ls_low"]["lsmean"]:.2f}', ls_lo_n=I6["ls_low"]["n"],
    ls_gap=f'{I6["ls_gap"]:.1f}', n_cells=I6["n_cells"], min_cell=I6["min_cell"],
    cells_u10_m3=I3["n_cells_under10"], min_cell_m3=I3["min_cell"],
    sas_lines=len((SITE/"sas"/"psychosocial_treatments_analysis.sas").read_text().splitlines()),
    sas_source=highlight((SITE/"sas"/"psychosocial_treatments_analysis.sas").read_text()),
    ncf_idc=f'{[c for c in I6["lsmeans"] if c["arm"]=="IDC+GDC" and c["gender"]=="Female" and c["race"]=="Non-Caucasian"][0]["lsmean"]:.2f}',
    ncf_idc_n=[c for c in I6["lsmeans"] if c["arm"]=="IDC+GDC" and c["gender"]=="Female" and c["race"]=="Non-Caucasian"][0]["n"],
    ncf_ct=f'{[c for c in I6["lsmeans"] if c["arm"]=="CT+GDC" and c["gender"]=="Female" and c["race"]=="Non-Caucasian"][0]["lsmean"]:.2f}',
    ncf_ct_n=[c for c in I6["lsmeans"] if c["arm"]=="CT+GDC" and c["gender"]=="Female" and c["race"]=="Non-Caucasian"][0]["n"],
    ncf_gdc=f'{[c for c in I6["lsmeans"] if c["arm"]=="GDC" and c["gender"]=="Female" and c["race"]=="Non-Caucasian"][0]["lsmean"]:.2f}',
    ncf_gdc_n=[c for c in I6["lsmeans"] if c["arm"]=="GDC" and c["gender"]=="Female" and c["race"]=="Non-Caucasian"][0]["n"],
    colab=("https://colab.research.google.com/github/johnfisher-ai/"
           "fisher-analysis-psychosocial-treatments/blob/main/notebooks/psychosocial_treatments_analysis.ipynb"),
)

PAGES = [
 ("index.html","","Psychosocial Treatments for Cocaine Dependence",
  "Four psychosocial treatments compared in 487 randomized patients from the NIDA Collaborative Cocaine Treatment Study, analysed with ANCOVA at months 3 and 6."),
 ("analysis.html","analysis.html","The Statistical Analysis",
  "ANCOVA at two timepoints with effect sizes and intervals, retention, assumption checks on the correct residuals, and the cell sizes behind the subgroup findings."),
 ("code.html","code.html","The Code",
  "The SAS program behind the analysis, with a Python notebook that reproduces the models."),
 ("writeup.html","writeup.html","The Write-Up",
  "The original presentation of the analysis, and how the site's figures relate to it."),
]

if __name__ == "__main__":
    for f, path, title, desc in PAGES:
        t = (TEMPLATES / f).read_text()
        (PUBLIC / f).write_text(t.format(meta=meta(title, desc, path), nav=nav(path or "./"), **CTX),
                                encoding="utf-8")
        print(f"  {f:16s} {len((PUBLIC/f).read_text()):7,d} bytes")
