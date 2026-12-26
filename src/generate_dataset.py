"""Generate a SIMULATED workforce dataset for an Indian IT services company.

IMPORTANT: every row is synthetic. No real employee, company or personal data is used.

Why this file exists
--------------------
No open dataset with 10,000+ Indian employee records (with attrition, salary and
overtime) was available for this project, so we simulate one. Every assumption is
written down below. Because the data is simulated, the analysis can only show
that the *method* works; it cannot say anything about real companies.

The "true effects" in TRUE_EFFECTS are the rules used to decide who leaves.
The notebook compares what it finds against these rules (a useful check that
the analysis is correct, which is impossible with real data).

Run:  python src/generate_dataset.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_EMPLOYEES = 20_000
TARGET_ATTRITION = 0.175          # overall share of employees who left in the last 12 months
ROOT = Path(__file__).resolve().parents[1]
OUT_FILE = ROOT / "data" / "raw" / "hr_employee_attrition_simulated.csv"

# --------------------------------------------------------------------------- assumptions
# department: (headcount weight, salary multiplier, base overtime probability, attrition effect)
DEPARTMENTS = {
    "Software Development":      (0.30, 1.05, 0.35,  0.00),
    "Quality Assurance":         (0.12, 0.92, 0.30,  0.05),
    "Data & Analytics":          (0.10, 1.15, 0.30, -0.10),
    "Infrastructure & Support":  (0.15, 0.90, 0.40,  0.15),
    "Delivery Management":       (0.08, 1.10, 0.45,  0.20),
    "Sales & Pre-sales":         (0.08, 1.00, 0.30,  0.50),
    "Human Resources":           (0.04, 0.95, 0.10, -0.20),
    "Finance & Admin":           (0.05, 0.97, 0.20, -0.35),
    "Customer Operations":       (0.08, 0.85, 0.30,  0.30),
}
FEMALE_SHARE = {"Software Development": .33, "Quality Assurance": .40, "Data & Analytics": .35,
                "Infrastructure & Support": .22, "Delivery Management": .38, "Sales & Pre-sales": .35,
                "Human Resources": .62, "Finance & Admin": .45, "Customer Operations": .42}

# job level: (weight, experience mean, sd, min, max, median CTC in lakh per annum, CTC sigma)
LEVELS = {
    "L1 - Graduate Trainee": (0.14, 0.6, 0.5, 0, 2, 4.0, 0.15),
    "L2 - Associate":        (0.38, 3.0, 1.5, 1, 7, 6.5, 0.20),
    "L3 - Senior Associate": (0.27, 7.0, 2.0, 4, 12, 11.0, 0.22),
    "L4 - Team Lead":        (0.15, 11.0, 2.5, 7, 18, 18.0, 0.20),
    "L5 - Manager":          (0.06, 15.0, 3.5, 10, 28, 30.0, 0.25),
}
CITIES = {"Bengaluru": .28, "Hyderabad": .16, "Pune": .15, "Chennai": .11, "Gurugram": .08,
          "Noida": .07, "Mumbai": .07, "Kochi": .03, "Kolkata": .03, "Ahmedabad": .02}
WORK_MODES = ["Office", "Hybrid", "Remote"]

# The rules that decide who leaves (log-odds). Positive = more likely to leave.
TRUE_EFFECTS = {
    "overtime_yes": 0.85,                  # works overtime
    "job_satisfaction_per_point": -0.55,   # each extra point (1-4 scale)
    "work_life_balance_per_point": -0.25,  # each extra point (1-4 scale)
    "compa_ratio_per_unit": -3.0,          # salary / median salary of same department & level
    "years_since_promotion_per_year": 0.12,  # capped at 6 years
    "hike_pct_per_point": -0.06,           # each extra point of last salary hike %
    "prev_companies_per_company": 0.12,    # capped at 5
    "age_per_year": -0.015,                # older = slightly less likely to leave
    "tenure_under_1y": 0.50,
    "tenure_1_to_2y": 0.35,
    "tenure_4_to_8y": -0.30,
    "tenure_8y_plus": -0.60,
    "work_mode_office": 0.20,
    "work_mode_remote": -0.15,
    "commute_km_per_km": 0.012,            # only for non-remote employees
    "single": 0.10,
    "gender": 0.0,                         # no effect by design
    "education": 0.0,                      # no effect by design
    "training_hours": 0.0,                 # no effect by design
    "city": 0.0,                           # no effect by design
}
DEPT_EFFECTS = {d: v[3] for d, v in DEPARTMENTS.items()}


def _expit(x):
    return 1 / (1 + np.exp(-x))


def _to_scale(latent, cuts):
    """Turn a continuous score into a 1-4 rating using population shares in `cuts`."""
    edges = np.quantile(latent, np.cumsum(cuts))
    return np.digitize(latent, edges) + 1


def generate(n=N_EMPLOYEES, seed=SEED):
    rng = np.random.default_rng(seed)

    dept_names = list(DEPARTMENTS)
    dept = rng.choice(dept_names, size=n, p=[DEPARTMENTS[d][0] for d in dept_names])
    level_names = list(LEVELS)
    level = rng.choice(level_names, size=n, p=[LEVELS[l][0] for l in level_names])

    # experience, tenure, age
    exp = np.array([np.clip(rng.normal(LEVELS[l][1], LEVELS[l][2]), LEVELS[l][3], LEVELS[l][4]) for l in level])
    exp = np.maximum(exp, 0.1)                                    # at least about one month of experience
    tenure = np.clip(exp * rng.beta(2.2, 1.6, n), 0.1, None)
    age = np.clip(np.round(21.5 + exp + rng.uniform(0, 2.5, n)), 21, 60).astype(int)
    exp = exp.round(1)
    tenure = np.minimum(tenure.round(1), exp)                     # tenure can never exceed total experience

    # demographics
    female = rng.random(n) < np.array([FEMALE_SHARE[d] for d in dept])
    gender = np.where(female, "Female", "Male")
    gender[rng.random(n) < 0.004] = "Other"
    p_married = np.clip((age - 24) / 10, 0, 0.85) * 0.92
    marital = np.where(rng.random(n) < p_married, "Married", "Single")
    marital[rng.random(n) < 0.015] = "Divorced"
    tech = np.isin(dept, ["Software Development", "Quality Assurance", "Data & Analytics", "Infrastructure & Support"])
    edu_tech = ["B.E./B.Tech", "M.Tech/M.S.", "MCA", "B.Sc/BCA", "MBA", "Other"]
    edu_biz = ["MBA", "B.E./B.Tech", "B.Com/BBA", "MCA", "B.Sc/BCA", "Other"]
    education = np.where(
        tech,
        rng.choice(edu_tech, n, p=[.62, .10, .14, .10, .02, .02]),
        rng.choice(edu_biz, n, p=[.30, .30, .20, .05, .10, .05]),
    )
    city = rng.choice(list(CITIES), n, p=list(CITIES.values()))

    # work pattern
    office_heavy = np.isin(dept, ["Human Resources", "Finance & Admin", "Customer Operations"])
    mode = np.where(
        office_heavy,
        rng.choice(WORK_MODES, n, p=[.55, .40, .05]),
        rng.choice(WORK_MODES, n, p=[.35, .50, .15]),
    )
    commute = np.clip(np.exp(rng.normal(2.3, 0.7, n)), 1, 60).round(1)
    p_ot = np.array([DEPARTMENTS[d][2] for d in dept]) + 0.05 * np.isin(level, level_names[3:])
    overtime = rng.random(n) < p_ot

    # pay
    ctc_med = np.array([LEVELS[l][5] for l in level])
    ctc_sig = np.array([LEVELS[l][6] for l in level])
    dept_mult = np.array([DEPARTMENTS[d][1] for d in dept])
    ctc = (ctc_med * dept_mult * np.exp(rng.normal(0, ctc_sig))).round(1)
    clean = pd.DataFrame({"dept": dept, "level": level, "ctc": ctc})
    compa = ctc / clean.groupby(["dept", "level"])["ctc"].transform("median").to_numpy()

    perf = rng.choice([1, 2, 3, 4, 5], n, p=[.04, .12, .50, .26, .08])
    hike = np.clip(4 + 1.8 * (perf - 1) + rng.normal(0, 2.5, n), 0, 25).round(1)
    hike = np.where(tenure >= 1, hike, np.nan)               # new joiners have had no hike yet
    hike_f = np.nan_to_num(hike, nan=8.0)                      # neutral value for the rules below

    yrs_promo = np.minimum(np.floor(tenure), rng.poisson(1.1, n) + (level == level_names[4])).astype(int)
    prev = np.where(exp < 1, 0, np.clip(rng.poisson(0.35 * np.maximum(exp, 0.01) ** 0.8), 0, 6)).astype(int)
    training = np.clip(rng.normal(24, 12, n), 0, 80).round().astype(int)

    # soft ratings
    ot = overtime.astype(float)
    remote = (mode == "Remote").astype(float)
    sat_latent = -0.45 * ot + 0.06 * (hike_f - 8) + 0.15 * (perf - 3) + rng.normal(0, 0.9, n)
    wlb_latent = -0.5 * ot - 0.012 * commute * (1 - remote) + 0.35 * remote + rng.normal(0, 0.9, n)
    satisfaction = _to_scale(sat_latent, [0.12, 0.20, 0.38])
    wlb = _to_scale(wlb_latent, [0.10, 0.20, 0.40])

    # who leaves
    E = TRUE_EFFECTS
    logit = (
        E["overtime_yes"] * ot
        + E["job_satisfaction_per_point"] * (satisfaction - 3)
        + E["work_life_balance_per_point"] * (wlb - 3)
        + E["compa_ratio_per_unit"] * (compa - 1)
        + E["years_since_promotion_per_year"] * np.minimum(yrs_promo, 6)
        + E["hike_pct_per_point"] * (hike_f - 8)
        + E["prev_companies_per_company"] * np.minimum(prev, 5)
        + E["age_per_year"] * (age - 30)
        + E["tenure_under_1y"] * (tenure < 1) + E["tenure_1_to_2y"] * ((tenure >= 1) & (tenure < 2))
        + E["tenure_4_to_8y"] * ((tenure >= 4) & (tenure < 8)) + E["tenure_8y_plus"] * (tenure >= 8)
        + E["work_mode_office"] * (mode == "Office") + E["work_mode_remote"] * remote
        + E["commute_km_per_km"] * (commute - 10) * (1 - remote)
        + E["single"] * (marital == "Single")
        + np.array([DEPT_EFFECTS[d] for d in dept])
    )
    lo, hi = -10.0, 10.0                                        # find the intercept that gives the target rate
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if _expit(logit + mid).mean() > TARGET_ATTRITION else (mid, hi)
    p_leave = _expit(logit + (lo + hi) / 2)
    left = rng.random(n) < p_leave

    df = pd.DataFrame({
        "employee_id": [f"EMP{i:06d}" for i in range(1, n + 1)],
        "age": age, "gender": gender, "marital_status": marital, "education": education, "city": city,
        "department": dept, "job_level": level,
        "total_experience_yrs": exp, "tenure_yrs": tenure, "annual_ctc_lpa": ctc,
        "last_hike_pct": hike, "performance_rating": perf, "work_mode": mode,
        "overtime": np.where(overtime, "Yes", "No"),
        "job_satisfaction": satisfaction.astype(float), "work_life_balance": wlb.astype(float),
        "commute_km": commute, "years_since_promotion": yrs_promo, "prev_companies": prev,
        "training_hours_last_year": training, "attrition": np.where(left, "Yes", "No"),
    })
    return inject_quality_issues(df, rng)


def inject_quality_issues(df, rng):
    """Add the kind of mess real HR extracts have, so the cleaning step has real work to do."""
    n = len(df)
    df = df.copy()
    # 1. missing survey answers and commute distance
    for col, share in [("job_satisfaction", 0.012), ("work_life_balance", 0.010), ("commute_km", 0.007)]:
        df.loc[rng.random(n) < share, col] = np.nan
    # 2. mixed spellings of city names (very common in Indian address data)
    df.loc[(df["city"] == "Bengaluru") & (rng.random(n) < 0.18), "city"] = "Bangalore"
    df.loc[(df["city"] == "Gurugram") & (rng.random(n) < 0.25), "city"] = "Gurgaon"
    # 3. stray spaces / capitals in department names
    odd = rng.random(n) < 0.005
    df.loc[odd, "department"] = df.loc[odd, "department"].str.upper() + " "
    # 4. salary typed in rupees instead of lakhs (e.g. 650000 instead of 6.5)
    wrong = rng.choice(n, size=12, replace=False)
    df.loc[wrong, "annual_ctc_lpa"] = (df.loc[wrong, "annual_ctc_lpa"] * 100_000).round()
    # 5. duplicated records
    dups = df.sample(20, random_state=1)
    df = pd.concat([df, dups]).sample(frac=1, random_state=2).reset_index(drop=True)
    return df


if __name__ == "__main__":
    data = generate()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUT_FILE, index=False)
    (OUT_FILE.parent / "true_effects.json").write_text(
        json.dumps({"seed": SEED, "target_attrition": TARGET_ATTRITION, "effects": TRUE_EFFECTS,
                    "department_effects": DEPT_EFFECTS}, indent=2))
    print(f"Saved {len(data):,} rows -> {OUT_FILE}")
    print(f"Attrition rate in file: {(data['attrition'] == 'Yes').mean():.2%}")
