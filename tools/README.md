# tools

```bash
bash tools/build.sh          # rebuild the pages
bash tools/build.sh --all    # also recompute from the trial data
```

## The two halves

**[raw]** stages need an authorised copy of the trial data in `../source/`. That data is
restricted patient-level clinical information and is never committed. Everything those
stages produce lands in `derived/` as aggregate results, and `derived/` **is** committed, so
the pages rebuild on any checkout without the trial data present.

| Stage | Reads | Writes |
|---|---|---|
| `compute_analysis.py` **[raw]** | trial data | `derived/analysis.json` |
| `make_figures.py` **[raw]** | trial data, derived | `derived/f1..f4.svg` |
| `make_notebook.py` **[raw]** | `derived/sim_params.json` | `notebooks/*.ipynb` |
| `build_pages.py` | derived, templates | `public/*.html` |

## Things that will bite you

**Never write patient-level anything into `derived/`.** It is committed. Counts, model
output and adjusted means only. `sim_params.json` holds aggregates for the synthetic
generator and must stay that way.

**The notebook cannot embed the data.** It simulates from aggregate parameters and says so
in its first cell. If that ever changes, the data-use terms decide, not convenience.

**Set the treatment reference explicitly.** SAS `CLASS` and statsmodels `C()` pick different
default reference levels. Contrasts will not match the SAS output unless
`Treatment('GDC')` is stated.

**Test assumptions on the model you report.** The original checked normality on residuals
from a model without the baseline covariate, which showed a month 6 violation the reported
model does not have. `compute_analysis.py` computes both so the difference stays visible.

**Cell sizes travel with subgroup estimates.** The three-way interaction splits the sample
into 16 cells, several under ten patients. Any adjusted mean published without its n is
misleading.

**The `proc print` statements in the SAS program are commented out.** They would print
patient rows. Leave them commented; output containing them is not publishable.
