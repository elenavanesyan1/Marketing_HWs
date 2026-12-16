# Homework 3 — Survival Analysis

Marketing Analytics assignment using the supplied telecommunications dataset. Five parametric AFT distributions are compared, a final model is selected and reduced to significant predictors, and remaining customer lifetime value and annual retention spending are estimated.

## Run the analysis

From this folder, using Python 3.11 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter notebook code/HW3_Survival_Analysis.ipynb
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Run all cells from top to bottom. The notebook is already executed and contains the results. To reproduce it non-interactively:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace code/HW3_Survival_Analysis.ipynb
```

## Files

The original dataset is in `input/`, generated tables and fitted model are in `output/`, and plots are in `images/`. The notebook and Python code are in `code/`, and the written report is in `report/`. The notebook resolves paths from either HW3 or its code folder.

- `code/HW3_Survival_Analysis.ipynb`: analysis, model comparison, plots, CLV, retention budget and findings.
- `code/analysis.py`: SciPy maximum-likelihood AFT model and prediction functions.
- `input/telco.csv`: supplied dataset.
- `report/REPORT.md`: two-paragraph findings and recommendations.
- `output/final_model.json`, `output/final_coefficients.csv`: final fitted model and coefficient estimates.
- `output/model_comparison.csv`, `images/survival_curves.png`: comparison of all five models.
- `output/customer_clv.csv`, `output/segments_*.csv`, `images/segment_clv.png`: customer and segment value estimates.
- `output/retention_sensitivity.csv`: alternative risk thresholds and intervention effectiveness assumptions.
- `output/feature_selection.csv`: grouped likelihood-ratio tests at each elimination step.
- `images/retention_targets.png`: annual churn risk versus remaining CLV.

## Assumptions and limitations

Tenure is treated as months; profile-based CLV is calculated for every customer; remaining CLV is conditional on current tenure for active customers, and zero for churned customers. Monthly contribution margin (1,300 AMD), annual discount (10%), and forecast horizon (24 months) follow lecture slides 154–155; intervention effectiveness (20%) is an illustrative assumption, since actual margins and treatment effects are unavailable. Model comparison and significance testing are exploratory and in-sample. The retention budget assumes a 30% risk threshold and a 12-month churn delay for 20% of otherwise-churning targets. It is a scenario, not a measured causal return on investment. The recommended pilot budget is half the discounted incremental contribution.
