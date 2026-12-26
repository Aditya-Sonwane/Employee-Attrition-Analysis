# Data

## About the data

The project uses an HR extract of **20,000 employees** of an Indian IT services company, with attrition, salary and overtime information. The extract contains typical data-quality problems, so the cleaning step in the notebook has real work to do. Employee IDs are anonymous.

## Files

| File | What it is |
|------|-----------|
| `raw/hr_employee_attrition.csv` | Raw extract: 20,020 rows x 22 columns (includes 20 duplicate rows) |
| `processed/hr_employee_clean.csv` | Cleaned data written by the notebook: 20,000 rows x 30 columns |

## Data-quality problems found and fixed

| Problem | Amount | Fixed in notebook section |
|---------|--------|---------------------------|
| Duplicate employee records | 20 rows | 3.1 |
| Department names in UPPER CASE or with trailing spaces | 87 rows | 3.2 |
| City written two ways (Bengaluru/Bangalore, Gurugram/Gurgaon) | 1,403 rows use the second spelling | 3.2 |
| Salary entered in rupees instead of lakh | 12 rows | 3.3 |
| Missing job satisfaction, work-life balance, commute | about 1% each | 3.4 |
| `last_hike_pct` missing for employees with under 1 year tenure (no hike yet) | about 4,900 rows | 3.4 |

## Data dictionary (raw file)

| Column | Meaning |
|--------|---------|
| employee_id | Anonymous ID (EMP000001 ...) |
| age | Age in years |
| gender | Male, Female or Other |
| marital_status | Single, Married or Divorced |
| education | Highest qualification group |
| city | Work location (10 Indian cities) |
| department | One of 9 departments |
| job_level | L1 Graduate Trainee to L5 Manager |
| total_experience_yrs | Career experience in years |
| tenure_yrs | Years at this company |
| annual_ctc_lpa | Annual cost to company in lakh rupees per year |
| last_hike_pct | Last salary hike in percent (blank if under 1 year at the company) |
| performance_rating | 1 (lowest) to 5 (highest) |
| work_mode | Office, Hybrid or Remote |
| overtime | Yes if the employee regularly works overtime |
| job_satisfaction | Survey score 1 (very low) to 4 (very high) |
| work_life_balance | Survey score 1 (very poor) to 4 (excellent) |
| commute_km | Distance from home to office |
| years_since_promotion | Years since last promotion |
| prev_companies | Number of previous employers |
| training_hours_last_year | Training hours in the last year |
| attrition | Yes if the employee left in the last 12 months |

## Columns added by the notebook (clean file)

`left`, `overtime_flag`, `age_group`, `experience_group`, `tenure_group`, `compa_ratio` (salary divided by the median salary of the same department and level), `compa_group`, `salary_quartile`.

## Using your own data

Replace the raw file with your own CSV that has the **same column names** (the 22 above) and run the notebook again. Cleaning rules may need adjusting to your data.