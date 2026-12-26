# HR Analytics — Employee Attrition Analysis (Indian IT Company)

A statistical analysis of **20,000 employees** of an Indian IT services company: who leaves, and which factors are linked to leaving. It covers data cleaning, attrition rates with confidence intervals, probability, sampling and the central limit theorem, hypothesis tests and logistic regression, all in one executed Jupyter notebook.

![Attrition by employee group](outputs/figures/21_retention_segments.png)

---

## Table of contents

1. [Project overview](#1-project-overview)
2. [Business problem](#2-business-problem)
3. [Dataset](#3-dataset)
4. [Objectives](#4-objectives)
5. [Technologies used](#5-technologies-used)
6. [Project workflow](#6-project-workflow)
7. [Analysis performed](#7-analysis-performed)
8. [Key findings](#8-key-findings)
9. [Business recommendations](#9-business-recommendations)
10. [How to run in VS Code](#10-how-to-run-in-vs-code)
11. [Using your own data](#11-using-your-own-data)
12. [Limitations](#12-limitations)
13. [Repository structure](#13-repository-structure)
14. [Author](#14-author)

---

## 1. Project overview

| | |
|---|---|
| **Type** | Statistical analysis (descriptive statistics, probability, sampling, hypothesis testing, regression) |
| **Records** | 20,020 raw rows, 20,000 employees after cleaning |
| **Main deliverable** | [`notebooks/02_hr_attrition_analysis.ipynb`](notebooks/02_hr_attrition_analysis.ipynb), with all outputs saved so it renders on GitHub |

## 2. Business problem

You are an HR data analyst at an Indian IT company whose staff turnover is rising. Management wants to know **why employees leave** and **which groups need retention effort**.

## 3. Dataset

- **Size:** 20,020 rows × 22 columns raw (including 20 duplicates), 20,000 × 30 after cleaning.
- **Indian context:** 10 Indian cities, 9 departments, salary in lakh rupees per annum (LPA), Indian-style job levels and education groups.
- **Overall attrition:** about 17% (employees who left in the last 12 months).
- **Content:** demographics, department, job level, experience, tenure, salary, last hike, performance rating, work mode, overtime, survey scores, commute, promotion history and the attrition flag.
- **Data quality issues handled in the notebook:** duplicate records, mixed spellings (Bengaluru/Bangalore), 12 salaries entered in rupees instead of lakh, and missing survey answers. See [`data/README.md`](data/README.md).

## 4. Objectives

- Clean a messy HR extract and document each decision.
- Measure attrition overall and by department, experience, age, tenure, satisfaction, pay and work mode, with confidence intervals.
- Test whether pay and overtime are associated with attrition, using effect sizes next to p-values.
- Apply probability, sampling and distribution theory to HR questions.
- Identify employee groups that need retention action.

## 5. Technologies used

Python 3 · pandas · NumPy · SciPy · statsmodels · Matplotlib · Seaborn · Jupyter Notebook (VS Code)

## 6. Project workflow

```
Inspect -> Clean -> Describe -> Attrition rates -> Salary / overtime tests
   -> Probability -> Sampling & CLT -> Correlation & hypothesis tests
   -> Logistic regression -> Risk groups -> Recommendations
```

## 7. Analysis performed

| # | Analysis | Notebook section |
|---|----------|------------------|
| 1 | Data inspection and cleaning (duplicates, units, spellings, missing values) | 2–3 |
| 2 | Descriptive statistics and employee demographics | 4–5 |
| 3 | Department-wise distribution | 6 |
| 4 | Salary distribution (skewness, QQ-plot, log transform) | 7, 13.5 |
| 5 | Experience and age analysis | 8 |
| 6 | Attrition rate, overall and by group, with Wilson confidence intervals | 9 |
| 7 | Salary vs attrition (Mann-Whitney, effect sizes, pay vs peers "compa-ratio") | 10 |
| 8 | Overtime vs attrition (chi-square, risk difference, relative risk, odds ratio) | 11 |
| 9 | Probability and conditional probability (Bayes, independence, total probability) | 12 |
| 10 | Sampling and distribution analysis (central limit theorem, confidence-interval coverage, stratified sampling, bootstrap, binomial) | 13 |
| 11 | Correlation matrix, 22 hypothesis tests with Holm correction, z-tests, Kruskal-Wallis | 14.1–14.3 |
| 12 | Logistic regression with odds ratios | 14.4 |
| 13 | Retention risk groups and business questions | 16–17 |

## 8. Key findings

All numbers come from the executed notebook.

### Headline numbers

| Measure | Value |
|---|---|
| Employees | 20,000 |
| Attrition rate | **17.0%** (3,403 left; 95% interval 16.5%–17.5%) |
| Overtime vs no overtime | **27.6% vs 11.6%** (relative risk 2.38, odds ratio 2.91) |
| Pay below 0.9 of peers vs above 1.1 | **25.0% vs 9.3%** |
| First-year employees vs 8+ years | **20.5% vs 11.7%** |
| Office vs remote | 18.6% vs 12.6% |
| Model fit (logistic regression) | pseudo R² 0.16, AUC 0.78 |

### Answers to the business questions

| Question | Answer |
|---|---|
| Which department has the highest attrition? | **Sales & Pre-sales, 22.0%** (95% interval 20.1%–24.1%), then Customer Operations (20.1%). Human Resources is lowest (10.7%). Department differences are real but small (Cramér's V = 0.08). |
| Does salary have an association with attrition? | **Yes, mainly relative to peers.** Raw salary gap: Cohen's d −0.26. Pay versus peers in the same department and level: d −0.48. Each +0.1 in compa-ratio goes with 26% lower odds of leaving (OR 0.74). |
| Which experience group has the highest turnover? | **0–1 year of experience (20.3%)** and, by years at the company, **under 1 year (20.5%)**. The lowest is 10+ years (14.2%) and 8+ years at the company (11.7%). |
| Does overtime influence attrition? | **Yes, strongly.** The odds ratio is 2.91, and 2.29 (95% interval 2.10–2.50) after adjusting for the other factors. |
| Are employees with lower job satisfaction more likely to leave? | **Yes.** Attrition is 35.5% / 23.9% / 14.8% / 7.7% at satisfaction 1 / 2 / 3 / 4. Each extra point lowers the odds of leaving by 43% (OR 0.57). |
| Which employee groups require retention strategies? | See the table below. |

### Groups that need retention action

| Group | Employees | Attrition | vs company average |
|---|---|---|---|
| Overtime and job satisfaction 1–2 | 2,901 | 37.4% | 2.2x |
| Sales & Pre-sales with overtime | 505 | 33.3% | 2.0x |
| First 2 years at the company and overtime | 2,757 | 33.1% | 1.9x |
| Paid below peers and 3+ years since promotion | 325 | 23.1% | 1.4x |
| Office-based with a 25 km+ commute | 723 | 22.4% | 1.3x |
| *Top performers with a hike under 5% (did not stand out)* | 183 | 16.9% | 1.0x |
| *No overtime, satisfaction 3–4, 4+ years (most stable)* | 2,975 | 5.9% | 0.3x |

### Charts

**Attrition by department** (dots = rate, lines = 95% confidence interval)

![Attrition by department](outputs/figures/07_attrition_by_department.png)

**Overtime and low satisfaction add up**

![Conditional probability](outputs/figures/12_conditional_probability_overtime_satisfaction.png)

**Pay versus peers is linked to attrition more than raw salary**

![Salary vs attrition](outputs/figures/10_salary_vs_attrition.png)

**Attrition by satisfaction, work-life balance and work mode**

![Attrition by satisfaction](outputs/figures/09_attrition_by_satisfaction_wlb_workmode.png)

**Central limit theorem: skewed salaries, bell-shaped sample means**

![Central limit theorem](outputs/figures/13_central_limit_theorem.png)

**Strength of association with attrition for every variable** (orange = significant after Holm correction)

![Association strength](outputs/figures/18_association_strength_with_attrition.png)

**Logistic regression: adjusted odds ratios**

![Odds ratios](outputs/figures/19_logistic_regression_odds_ratios.png)

<details>
<summary><b>More charts</b> (click to expand)</summary>

| | |
|---|---|
| ![Demographics](outputs/figures/01_demographics.png) | ![City](outputs/figures/02_city_headcount.png) |
| ![Departments](outputs/figures/03_department_headcount.png) | ![Salary](outputs/figures/04_salary_distribution.png) |
| ![Median salary](outputs/figures/05_median_salary_heatmap.png) | ![Experience](outputs/figures/06_experience_age_salary.png) |
| ![Attrition by experience](outputs/figures/08_attrition_by_experience_age_tenure.png) | ![Overtime](outputs/figures/11_overtime_vs_attrition.png) |
| ![Sampling](outputs/figures/14_sampling_distribution_attrition.png) | ![Stratified](outputs/figures/15_simple_vs_stratified_sampling.png) |
| ![QQ](outputs/figures/16_qq_plots_salary.png) | ![Correlation](outputs/figures/17_correlation_matrix.png) |

</details>

Summary tables are saved as CSV files in [`outputs/tables/`](outputs/tables).

### What else the statistics show

- **16 of 22 variables** are significantly linked to attrition after Holm correction. **City, education, gender and training hours are not**, and neither are previous companies or years since promotion on their own, although both show clear effects once age and tenure are held fixed.
- **Large samples make almost everything look significant**, so effect sizes matter more than p-values.
- The 95% confidence interval contained the true rate in **94.8%, 94.8% and 95.0%** of 4,000 samples of 50, 200 and 1,000 employees, as theory predicts.
- **Stratified sampling** barely beats simple random sampling here (theory: −0.6% variance for department, −4.1% for overtime), because no single factor explains much of attrition.
- The regression explains only about 16% of the variation, so **who leaves is only partly predictable**.

## 9. Business recommendations

| Priority | Recommendation | Evidence |
|---|---|---|
| 1 | **Reduce overtime and review workload**, starting with employees who report low satisfaction. | 37.4% attrition for overtime plus satisfaction 1–2. |
| 2 | **Strengthen onboarding and the first two years.** | 20.5% attrition in year one; 33.1% with overtime. |
| 3 | **Review pay against peers** and correct employees below 0.9 of their department and level median. | 25.0% vs 9.3% attrition by pay band. |
| 4 | **Focus on Sales & Pre-sales**, especially staff with overtime. | 22.0% department rate; 33.3% with overtime. |
| 5 | **Investigate why office-based staff leave more** (commute, flexibility). | 18.6% office vs 12.6% remote. |
| 6 | **Do not target retention programmes by gender, education or training hours.** | No association after correction. |

## 10. How to run in VS Code

**Requirements:** Python 3.10 or newer, and VS Code with the *Python* and *Jupyter* extensions.

```bash
# 1. Clone the repository
git clone https://github.com/Aditya-Sonwane/Employee-Attrition-Analysis.git
cd indian-hr-attrition-analysis

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 3. Install the libraries
pip install -r requirements.txt
```

4. The raw data is already in `data/raw/`.
5. Open `notebooks/02_hr_attrition_analysis.ipynb` in VS Code, choose the `.venv` kernel and click **Run All**. It takes about 1–2 minutes and rewrites all charts in `outputs/figures/` and tables in `outputs/tables/`.

## 11. Using your own data

1. Prepare a CSV with the same 22 column names as in [`data/README.md`](data/README.md) and save it over the raw file in `data/raw/` (or change `RAW_FILE` in `src/helpers.py`).
2. Run the notebook. The cleaning rules (duplicates, spellings, salary units) may need adjusting to your data.
3. Re-read every interpretation: the text was written for the results of this dataset.

## 12. Limitations

- **Association, not cause.** Overtime and attrition move together, but the analysis cannot prove that cutting overtime would reduce attrition.
- **Single company, single snapshot.** Results describe this dataset and may not hold for other organisations.
- **Unmeasured drivers.** Factors such as manager quality, career growth or external job offers are not in the data.
- **No time dimension.** Attrition is a yes/no flag for the last 12 months, with no exit dates or reasons (voluntary vs involuntary).
- **Small groups give imprecise estimates** (for example gender "Other", n = 82).
- Salaries are stated in LPA; no cost-of-attrition (replacement cost) estimate is made because the data has none.

## 13. Repository structure

```
indian-hr-attrition-analysis/
├── README.md
├── requirements.txt
├── .gitignore
├── notebooks/
│   └── 02_hr_attrition_analysis.ipynb   # full analysis, outputs included
├── src/
│   └── helpers.py                       # paths, chart style, statistics helpers
├── data/
│   ├── README.md                        # data dictionary, data-quality issues
│   ├── raw/
│   │   └── hr_employee_attrition.csv    # raw HR extract
│   └── processed/
│       └── hr_employee_clean.csv
└── outputs/
    ├── figures/                         # 21 charts
    └── tables/                          # summary tables (CSV)
```

