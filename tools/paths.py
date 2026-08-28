"""Shared paths and study constants."""
from pathlib import Path

SITE      = Path(__file__).resolve().parents[1]
WORKSPACE = SITE.parent
SOURCE    = WORKSPACE / "source"
DERIVED   = SITE / "tools" / "derived"
TEMPLATES = SITE / "tools" / "templates"
PUBLIC    = SITE / "public"
NOTEBOOKS = SITE / "notebooks"

BASE_URL = "https://johnfisher-ai.github.io/fisher-analysis-psychosocial-treatments"

# Restricted clinical trial data. Never committed, never copied into this repo.
DATA_FILE = "finalcoke.sas7bdat"

OUTCOME   = "BEH_ARS"      # Addiction Recovery Scale, behaviour subscale
BASELINE  = "ps_BEH_ARS"
ARM       = "TX_COND"
MONTHS    = (3, 6)

ARMS   = {1: "IDC+GDC", 2: "CT+GDC", 3: "SE+GDC", 4: "GDC"}
GENDER = {0: "Male", 1: "Female"}
RACE   = {0: "Caucasian", 1: "Non-Caucasian"}
REFERENCE_ARM = "GDC"      # group drug counselling alone; every arm receives GDC

# Values reported in the existing write-up, for cross-checking. Not a source of truth.
REPORTED = {
    3: {"tx_p": .0110, "F": 37.45, "r2": .343},
    6: {"tx_p": .2580, "F": 27.34, "r2": .252},
    "m3_2way_r2": .351, "m3_2way_tx_p": .0063, "m3_2way_gender_p": .9953,
    "m3_3way_r2": .359, "m3_3way_tx_p": .0089, "m3_3way_gender_p": .9808, "m3_3way_race_p": .3540,
    "mixed_tx_p": .0415,
}

def require_raw():
    p = SOURCE / DATA_FILE
    if not p.exists():
        raise SystemExit(
            f"Trial data not found: {p}\n"
            "This is restricted patient-level clinical trial data. It is never committed and\n"
            "is not redistributable. This step only runs on a machine holding an authorised\n"
            "copy. The aggregate files in tools/derived/ let every later step run without it.")
    return p

def load_trial():
    """Long-format trial data, one row per patient-month."""
    import pandas as pd
    df = pd.read_sas(require_raw(), format="sas7bdat", encoding="latin-1")
    df["arm"] = df[ARM].map(ARMS)
    df["gender"] = df["GENDER"].map(GENDER)
    df["race"] = df["RACE"].map(RACE)
    return df

def month_frame(df, month, extra=()):
    """One timepoint, complete on outcome, baseline and arm, plus any extra columns."""
    d = df[df.MONTH == month]
    need = [OUTCOME, BASELINE, ARM, *extra]
    return d.dropna(subset=need).copy()
