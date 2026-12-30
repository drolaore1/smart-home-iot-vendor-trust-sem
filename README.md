# smart-home-iot-vendor-trust-sem
Reproducible Python analysis supporting the study Organizational and Environmental Security Determinants of Vendor Trust in Smart Home IoT Systems: An Empirical Study, using covariance-based structural equation modeling (CB-SEM).

## Overview

This study examines associations between perceived security determinants and vendor trust using survey responses from 404 smart home users and covariance-based structural equation modeling (CB-SEM).

- **Organizational determinants:** Vendor Transparency (TRANS), Update Integrity (UPDINT), Security Governance (GOV).
- **Environmental determinants:** Regulatory Expectations (REG), Industry Standards (STD), Ecosystem Interoperability (ECOINT), Cybersecurity Climate (CYBERCL).
- **Outcome:** Vendor Trust (TRUST).

The primary model comprises 31 indicators across eight first-order constructs and two correlated higher-order predictors.

## Repository Structure

```text
smart-home-iot-vendor-trust-sem/
├── README.md
├── final_analysis.py
├── requirements.txt
├── LICENSE
├── .gitignore
├── data/
│   └── questionnaire_item_mapping.csv
└── results/
    ├── all_model_fit_comparison.csv
    ├── complete_first_order_htmt.csv
    ├── primary_higher_order_loadings.csv
    ├── Primary_Model_31_parameters.csv
    ├── primary_reliability_ave.csv
    ├── primary_structural_results.csv
    ├── Sensitivity_TRANS4_parameters.csv
    ├── Sensitivity_Trust_Wording_parameters.csv
    ├── structural_sensitivity_comparison.csv
    ├── trans4_reliability_ave.csv
    └── trust_wording_cr_ave_comparison.csv
```

The `data/` directory contains the questionnaire indicator-to-construct mapping. The `results/` directory provides statistical outputs for measurement reliability, discriminant validity, higher-order factor loadings, structural relationships, model fit, and sensitivity analyses.

Respondent-level survey data are not included in this repository.

## Analysis

`final_analysis.py` performs data preparation and validation, estimates the primary higher-order SEM, and exports standardized parameters, model-fit statistics, composite reliability (CR), average variance extracted (AVE), and first-order HTMT results. It also evaluates:

1. Response-pattern sensitivity (N = 342 after excluding 62 uniform-response observations).
2. Indicator-wording sensitivity (29 indicators, excluding UPDINT5 and CYBERCL3).
3. Vendor Transparency sensitivity (32 indicators, including TRANS4).
4. A single general higher-order factor model.
5. A correlated first-order factor model.

## Requirements

The analysis was conducted using Python 3.14 (64-bit) with the following packages:

- NumPy 2.4.0
- pandas 2.3.3
- semopy 2.3.11
- tqdm

Install the required dependencies using:

```bash
python -m pip install -r requirements.txt
```

## Reproducing the analysis

Place an authorized copy of `Quantitative.csv` alongside `final_analysis.py`, then run:
Full computational reproduction requires authorized access to the respondent-level dataset because the public repository contains statistical outputs and questionnaire item mappings but not individual survey responses.

```bash
python final_analysis.py
```

The questionnaire export is expected to contain item wording in the first row, item codes in the second row, and survey responses in subsequent rows. The script converts seven-point Likert responses to numeric values, saves `Quantitative_clean.csv`, and writes analysis tables to the directory specified by `OUTPUT_DIR` in the script.

## Primary-model results

| Statistic | Estimate |
|---|---:|
| Sample size | 404 |
| Indicators | 31 |
| Organizational Security determinants → Trust (standardized β) | 0.533 |
| Environmental Security determinants → Trust (standardized β) | 0.259 |
| Higher-order factor correlation | 0.819 |
| Vendor Trust R² | 0.576 |
| CFI | 0.910 |
| TLI | 0.901 |
| RMSEA | 0.074 |

The findings describe cross-sectional associations, not causal effects. The higher-order factors exhibit substantial overlap, and alternative specifications remain plausible.

## Data availability

Respondent-level survey data are not included in this repository. Access requests should be directed to the corresponding author and are subject to research ethics, consent, and applicable data-sharing requirements.

## Citation

Please cite the associated manuscript when using this analysis. Publication details will be added when available.
