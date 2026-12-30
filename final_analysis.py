"""
=======================================================================
FINAL STATISTICAL ANALYSIS
=======================================================================

Organizational and Environmental Security Determinants of
Vendor Trust in Smart Home IoT Systems: An Empirical Study

ANALYTICAL OBJECTIVES

1. Prepare and validate the quantitative survey dataset.
2. Estimate the primary higher-order structural equation model.
3. Assess reliability and convergent validity.
4. Calculate the complete first-order HTMT matrix.
5. Evaluate higher-order factor loadings.
6. Estimate structural relationships and explained variance.
7. Assess overall model fit.
8. Conduct response-pattern sensitivity analysis.
9. Conduct measurement sensitivity analysis.
10. Evaluate the inclusion of TRANS4.
11. Compare alternative SEM specifications.
12. Export reproducible statistical results.

PRIMARY MODEL

Organizational Determinants:
    Vendor Transparency
    Update Integrity
    Security Governance

Environmental Determinants:
    Regulatory Expectations
    Industry Standards
    Ecosystem Interoperability
    Cybersecurity Climate

Dependent Variable:
    Trust

Sample:
    N = 404

Primary Indicators:
    31

Software:
    Python
    pandas
    numpy
    semopy

=======================================================================
"""


# =====================================================================
# SECTION 1: IMPORT LIBRARIES
# =====================================================================

from pathlib import Path

import numpy as np
import pandas as pd

from semopy import Model, calc_stats
from tqdm.auto import tqdm


# =====================================================================
# SECTION 2: FILE LOCATIONS
# =====================================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "Quantitative.csv"

CLEAN_DATA_FILE = BASE_DIR / "Quantitative_clean.csv"

OUTPUT_DIR = BASE_DIR / "final_outputs"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# =====================================================================
# SECTION 3: QUESTIONNAIRE CONSTRUCTS
# =====================================================================

# The primary model contains 31 observed indicators.

CONSTRUCTS = {

    "TRANS": [
        "TRANS1",
        "TRANS2",
        "TRANS3"
    ],

    "UPDINT": [
        "UPDINT1",
        "UPDINT2",
        "UPDINT3",
        "UPDINT4",
        "UPDINT5"
    ],

    "GOV": [
        "GOV1",
        "GOV2",
        "GOV3",
        "GOV4"
    ],

    "REG": [
        "REG1",
        "REG2",
        "REG3"
    ],

    "STD": [
        "STD1",
        "STD2",
        "STD3"
    ],

    "ECOINT": [
        "ECOINT1",
        "ECOINT2",
        "ECOINT3",
        "ECOINT4"
    ],

    "CYBERCL": [
        "CYBERCL1",
        "CYBERCL2",
        "CYBERCL3"
    ],

    "TRUST": [
        "TRUST1",
        "TRUST2",
        "TRUST3",
        "TRUST4",
        "TRUST5",
        "TRUST6"
    ]

}

# Include TRANS4 in the data preparation stage so that
# its measurement sensitivity can be evaluated.

ALL_ITEMS = [

    item

    for indicators in CONSTRUCTS.values()

    for item in indicators

]

ALL_ITEMS.append("TRANS4")


# =====================================================================
# SECTION 4: DATA PREPARATION
# =====================================================================

# Original questionnaire structure:
#
# Row 1: Full questionnaire wording
# Row 2: Questionnaire indicator codes
# Row 3 onward: Participant responses
#
# The original dataset is preserved.

LIKERT_MAPPING = {

    "strongly disagree": 1,
    "disagree": 2,
    "somewhat disagree": 3,
    "neither agree or disagree": 4,
    "neither agree nor disagree": 4,
    "somewhat agree": 5,
    "agree": 6,
    "strongly agree": 7

}


def convert_response(value):

    """
    Convert seven-point Likert responses into numeric values.
    """

    if pd.isna(value):
        return np.nan

    response = str(value).strip().lower()

    if response in LIKERT_MAPPING:
        return LIKERT_MAPPING[response]

    try:
        return float(response)

    except ValueError:
        return np.nan


if not DATA_FILE.exists():

    raise FileNotFoundError(
        f"Missing dataset: {DATA_FILE}"
    )


raw_data = pd.read_csv(
    DATA_FILE,
    header=None,
    dtype=str,
    encoding="cp1252",
    low_memory=False
)

item_codes = (
    raw_data.iloc[1]
    .astype(str)
    .str.strip()
    .tolist()
)

missing_items = [

    item for item in ALL_ITEMS

    if item not in item_codes

]

if missing_items:

    raise ValueError(
        f"Missing questionnaire indicators: {missing_items}"
    )

duplicate_items = [

    item for item in ALL_ITEMS

    if item_codes.count(item) != 1

]

if duplicate_items:

    raise ValueError(
        f"Duplicate questionnaire indicators: {duplicate_items}"
    )


data = pd.DataFrame({

    item: raw_data.iloc[
        2:,
        item_codes.index(item)
    ].reset_index(drop=True).apply(
        convert_response
    )

    for item in ALL_ITEMS

})


# =====================================================================
# SECTION 5: DATA VALIDATION
# =====================================================================

if data.isna().any().any():

    raise ValueError(
        "Missing or unrecognized questionnaire responses detected."
    )

invalid_range = (
    (data < 1) |
    (data > 7) |
    (data % 1 != 0)
)

if invalid_range.any().any():

    raise ValueError(
        "Invalid seven-point Likert response detected."
    )

data = data.astype(int)

SAMPLE_SIZE = len(data)

if SAMPLE_SIZE != 404:

    print(
        f"WARNING: Expected 404 responses; found {SAMPLE_SIZE}."
    )

# Save the cleaned dataset with all 32 available indicators.

data.to_csv(
    CLEAN_DATA_FILE,
    index=False
)

print("\n" + "=" * 70)
print("DATA VALIDATION")
print("=" * 70)

print(f"Sample size: {SAMPLE_SIZE}")
print(f"Available indicators: {len(data.columns)}")
print(f"Missing values: {data.isna().sum().sum()}")
print(f"Cleaned dataset: {CLEAN_DATA_FILE}")


# =====================================================================
# SECTION 6: DEFINE HIGHER-ORDER SEM
# =====================================================================

def build_higher_order_model(constructs):

    """
    Build the reflective-reflective higher-order SEM.

    ORG is represented by:
        TRANS
        UPDINT
        GOV

    ENV is represented by:
        REG
        STD
        ECOINT
        CYBERCL

    Both higher-order factors predict TRUST.
    """

    measurement = "\n".join(

        construct + " =~ " + " + ".join(indicators)

        for construct, indicators in constructs.items()

    )

    structural = """

ORG =~ TRANS + UPDINT + GOV

ENV =~ REG + STD + ECOINT + CYBERCL

TRUST ~ ORG + ENV

ORG ~~ ENV

"""

    return measurement + "\n" + structural


# =====================================================================
# SECTION 7: MODEL ESTIMATION FUNCTION
# =====================================================================

def estimate_model(model_name, specification, model_data):

    """
    Estimate a SEM and export:
        Model specification
        Optimizer result
        Standardized parameters
        Fit statistics
    """

    print("\n" + "=" * 70)
    print(f"ESTIMATING: {model_name}")
    print("=" * 70)

    specification_file = (
        OUTPUT_DIR / f"{model_name}_specification.txt"
    )

    specification_file.write_text(
        specification,
        encoding="utf-8"
    )

    model = Model(specification)

    optimizer = model.fit(model_data, obj="MLW")

    (
        OUTPUT_DIR / f"{model_name}_optimizer.txt"
    ).write_text(
        str(optimizer),
        encoding="utf-8"
    )

    if not optimizer.success:

        raise RuntimeError(
            f"Model did not converge: {model_name}"
        )

    parameters = model.inspect(
        std_est=True
    )

    parameters.to_csv(
        OUTPUT_DIR / f"{model_name}_parameters.csv",
        index=False
    )

    fit = calc_stats(model).iloc[0]

    fit_results = {

        "Model": model_name,
        "N": len(model_data),
        "Indicators": len(model_data.columns),
        "Chi_Square": float(fit["chi2"]),
        "DoF": float(fit["DoF"]),
        "CFI": float(fit["CFI"]),
        "TLI": float(fit["TLI"]),
        "RMSEA": float(fit["RMSEA"]),
        "AIC": float(fit["AIC"]),
        "BIC": float(fit["BIC"])

    }

    pd.DataFrame(
        [fit_results]
    ).to_csv(
        OUTPUT_DIR / f"{model_name}_fit.csv",
        index=False
    )

    # Check parameter admissibility.

    variance_rows = parameters[
        (parameters["op"] == "~~") &
        (parameters["lval"] == parameters["rval"])
    ]

    negative_variance = bool(
        (variance_rows["Estimate"] < 0).any()
    )

    loading_rows = parameters[
        (parameters["op"] == "~")
    ]

    # Exclude structural regressions when checking loadings.
    measurement_loadings = loading_rows[
        ~loading_rows["lval"].eq("TRUST")
    ]

    excessive_loading = bool(
        (measurement_loadings["Est. Std"].abs() > 1).any()
    )

    fit_results["Negative_Variance"] = negative_variance
    fit_results["Loading_Above_One"] = excessive_loading

    print(
        f"CFI={fit_results['CFI']:.3f}, "
        f"TLI={fit_results['TLI']:.3f}, "
        f"RMSEA={fit_results['RMSEA']:.3f}"
    )

    return model, parameters, fit_results


# =====================================================================
# SECTION 8: RELIABILITY AND CONVERGENT VALIDITY
# =====================================================================

def calculate_reliability_ave(parameters, constructs):

    """
    Calculate composite reliability and average variance extracted.

    CR:
        (sum of standardized loadings)^2
        ----------------------------------
        (sum of loadings)^2 + sum(error variances)

    AVE:
        Mean squared standardized loading
    """

    results = []

    for construct, indicators in constructs.items():

        rows = parameters[
            (parameters["op"] == "~") &
            (parameters["rval"] == construct) &
            (parameters["lval"].isin(indicators))
        ]

        loadings = (
            rows["Est. Std"]
            .astype(float)
            .to_numpy()
        )

        if len(loadings) != len(indicators):

            raise ValueError(
                f"Missing loadings for {construct}"
            )

        error_variances = 1 - loadings**2

        cr = (
            np.sum(loadings)**2
            /
            (
                np.sum(loadings)**2 +
                np.sum(error_variances)
            )
        )

        ave = np.mean(loadings**2)

        results.append({

            "Construct": construct,
            "Indicators": len(indicators),
            "CR": cr,
            "AVE": ave

        })

    return pd.DataFrame(results)


# =====================================================================
# SECTION 9: COMPLETE FIRST-ORDER HTMT
# =====================================================================

def calculate_htmt_matrix(model_data, constructs):

    """
    Calculate the complete first-order HTMT matrix.

    Absolute Pearson correlations are used.
    """

    correlation_matrix = model_data.corr().abs()

    names = list(constructs.keys())

    def monotrait_mean(construct):

        indicators = constructs[construct]

        values = [

            correlation_matrix.loc[a, b]

            for i, a in enumerate(indicators)

            for b in indicators[i + 1:]

        ]

        return np.mean(values)

    matrix = pd.DataFrame(
        np.eye(len(names)),
        index=names,
        columns=names
    )

    for i, construct_a in enumerate(names):

        for construct_b in names[i + 1:]:

            heterotrait = np.mean([

                correlation_matrix.loc[a, b]

                for a in constructs[construct_a]

                for b in constructs[construct_b]

            ])

            denominator = np.sqrt(
                monotrait_mean(construct_a)
                *
                monotrait_mean(construct_b)
            )

            matrix.loc[
                construct_a,
                construct_b
            ] = heterotrait / denominator

            matrix.loc[
                construct_b,
                construct_a
            ] = heterotrait / denominator

    return matrix


# =====================================================================
# SECTION 10: EXTRACT STRUCTURAL COEFFICIENTS AND R-SQUARED
# =====================================================================

def get_path(parameters, dependent, predictor):

    rows = parameters[
        (parameters["lval"] == dependent) &
        (parameters["op"] == "~") &
        (parameters["rval"] == predictor)
    ]

    if len(rows) != 1:

        raise ValueError(
            f"Missing path: {dependent} ~ {predictor}"
        )

    return float(rows["Est. Std"].iloc[0])


def extract_structural_results(parameters):

    """
    Calculate model-implied R-squared using standardized paths.
    """

    beta_org = get_path(
        parameters,
        "TRUST",
        "ORG"
    )

    beta_env = get_path(
        parameters,
        "TRUST",
        "ENV"
    )

    covariance = parameters[
        (parameters["op"] == "~~") &
        (
            (
                (parameters["lval"] == "ORG") &
                (parameters["rval"] == "ENV")
            )
            |
            (
                (parameters["lval"] == "ENV") &
                (parameters["rval"] == "ORG")
            )
        )
    ]

    if len(covariance) != 1:

        raise ValueError(
            "Missing ORG-ENV covariance."
        )

    correlation = float(
        covariance["Est. Std"].iloc[0]
    )

    r_squared = (
        beta_org**2 +
        beta_env**2 +
        2 * beta_org * beta_env * correlation
    )

    return {

        "ORG_to_TRUST": beta_org,
        "ENV_to_TRUST": beta_env,
        "ORG_ENV_Correlation": correlation,
        "TRUST_R2": r_squared

    }


# =====================================================================
# SECTION 11: PRIMARY SEM ANALYSIS
# =====================================================================

primary_items = [

    item

    for indicators in CONSTRUCTS.values()

    for item in indicators

]

primary_data = data[primary_items].copy()

primary_specification = build_higher_order_model(
    CONSTRUCTS
)

(
    primary_model,
    primary_parameters,
    primary_fit
) = estimate_model(
    "Primary_Model_31",
    primary_specification,
    primary_data
)

# Reliability and AVE.

primary_reliability = calculate_reliability_ave(
    primary_parameters,
    CONSTRUCTS
)

primary_reliability.to_csv(
    OUTPUT_DIR / "primary_reliability_ave.csv",
    index=False
)

# Complete first-order HTMT.

primary_htmt = calculate_htmt_matrix(
    primary_data,
    CONSTRUCTS
)

primary_htmt.to_csv(
    OUTPUT_DIR / "complete_first_order_htmt.csv"
)

# Higher-order loadings.

higher_order_loadings = primary_parameters[
    (primary_parameters["op"] == "~") &
    (primary_parameters["rval"].isin(["ORG", "ENV"])) &
    (~primary_parameters["lval"].eq("TRUST"))
]

higher_order_loadings.to_csv(
    OUTPUT_DIR / "primary_higher_order_loadings.csv",
    index=False
)

# Structural results.

primary_structural = extract_structural_results(
    primary_parameters
)

pd.DataFrame(
    [primary_structural]
).to_csv(
    OUTPUT_DIR / "primary_structural_results.csv",
    index=False
)


# =====================================================================
# SECTION 11A: BOOTSTRAP CONFIDENCE INTERVALS AND ADMISSIBILITY
# =====================================================================
# Purpose:
# Estimate 95% percentile bootstrap confidence intervals for the
# standardized structural relationships in the primary SEM.
#
# H1: Organizational Security Determinants -> Vendor Trust
# H2: Environmental Security Determinants -> Vendor Trust
#
# The original 404 observations and 31-indicator model remain unchanged.
# Bootstrap samples are drawn with replacement.
#
# The analysis:
#   1. Estimates 2,000 bootstrap replications.
#   2. Displays a live progress bar.
#   3. Checks model convergence.
#   4. Checks negative estimated variances.
#   5. Checks invalid latent-factor correlations.
#   6. Checks non-finite parameter estimates.
#   7. Preserves the original converged bootstrap estimates.
#   8. Separately identifies admissible model solutions.
#   9. Exports diagnostic and confidence interval results.
#
# Large standardized regression coefficients are not automatically
# classified as inadmissible.
# =====================================================================

BOOTSTRAP_REPLICATIONS = 2000
BOOTSTRAP_SEED = 2026
CONFIDENCE_LEVEL = 0.95

ADMISSIBILITY_TOLERANCE = 1e-8

rng = np.random.default_rng(BOOTSTRAP_SEED)

bootstrap_results = []
bootstrap_diagnostics = []

failed_replications = 0
inadmissible_replications = 0


# =====================================================================
# SECTION 11A-1: BOOTSTRAP ADMISSIBILITY FUNCTION
# =====================================================================

def check_bootstrap_admissibility(parameters):
    """
    Evaluate an estimated bootstrap SEM solution.

    Checks:
        1. Non-finite parameter estimates.
        2. Negative estimated variances.
        3. Invalid standardized latent-factor correlations.

    Returns:
        Dictionary containing diagnostic flags and admissibility.
    """

    diagnostics = {
        "Non_Finite_Estimates": False,
        "Negative_Variance": False,
        "Invalid_Latent_Correlation": False,
        "Admissible": True
    }

    # ---------------------------------------------------------------
    # 1. Check non-finite parameter estimates.
    # ---------------------------------------------------------------

    estimates = pd.to_numeric(
        parameters["Estimate"],
        errors="coerce"
    )

    standardized = pd.to_numeric(
        parameters["Est. Std"],
        errors="coerce"
    )

    if (
        not np.isfinite(estimates).all()
        or not np.isfinite(standardized).all()
    ):
        diagnostics["Non_Finite_Estimates"] = True

    # ---------------------------------------------------------------
    # 2. Check negative estimated variances.
    # ---------------------------------------------------------------

    variance_rows = parameters[
        (parameters["op"] == "~~")
        &
        (parameters["lval"] == parameters["rval"])
    ]

    variances = pd.to_numeric(
        variance_rows["Estimate"],
        errors="coerce"
    )

    if (
        variances < -ADMISSIBILITY_TOLERANCE
    ).any():
        diagnostics["Negative_Variance"] = True

    # ---------------------------------------------------------------
    # 3. Check standardized latent-factor correlations.
    # ---------------------------------------------------------------

    latent_constructs = {
        "ORG",
        "ENV",
        "TRANS",
        "UPDINT",
        "GOV",
        "REG",
        "STD",
        "ECOINT",
        "CYBERCL",
        "TRUST"
    }

    latent_covariances = parameters[
        (parameters["op"] == "~~")
        &
        (parameters["lval"] != parameters["rval"])
        &
        (parameters["lval"].isin(latent_constructs))
        &
        (parameters["rval"].isin(latent_constructs))
    ]

    correlations = pd.to_numeric(
        latent_covariances["Est. Std"],
        errors="coerce"
    )

    if (
        correlations.abs()
        > 1 + ADMISSIBILITY_TOLERANCE
    ).any():
        diagnostics["Invalid_Latent_Correlation"] = True

    # ---------------------------------------------------------------
    # 4. Determine overall admissibility.
    # ---------------------------------------------------------------

    diagnostics["Admissible"] = not any([
        diagnostics["Non_Finite_Estimates"],
        diagnostics["Negative_Variance"],
        diagnostics["Invalid_Latent_Correlation"]
    ])

    return diagnostics


# =====================================================================
# SECTION 11A-2: RUN BOOTSTRAP ANALYSIS
# =====================================================================

print("\n" + "=" * 70)
print("BOOTSTRAP CONFIDENCE INTERVAL AND ADMISSIBILITY ANALYSIS")
print("=" * 70)

with tqdm(
    total=BOOTSTRAP_REPLICATIONS,
    desc="Bootstrap SEM",
    unit="replication",
    dynamic_ncols=True,
    colour="green"
) as progress:

    for replication in range(BOOTSTRAP_REPLICATIONS):

        replication_id = replication + 1

        # -----------------------------------------------------------
        # Initialize diagnostic record.
        # -----------------------------------------------------------

        diagnostic = {
            "Replication": replication_id,
            "Converged": False,
            "Non_Finite_Estimates": False,
            "Negative_Variance": False,
            "Invalid_Latent_Correlation": False,
            "Admissible": False,
            "Error": ""
        }

        # -----------------------------------------------------------
        # 1. Draw bootstrap sample with replacement.
        # -----------------------------------------------------------

        sampled_indices = rng.integers(
            low=0,
            high=len(primary_data),
            size=len(primary_data)
        )

        bootstrap_data = primary_data.iloc[
            sampled_indices
        ].reset_index(drop=True)

        # -----------------------------------------------------------
        # 2. Estimate the primary higher-order SEM.
        # -----------------------------------------------------------

        try:

            bootstrap_model = Model(
                primary_specification
            )

            optimizer = bootstrap_model.fit(
                bootstrap_data,
                obj="MLW"
            )

            if not optimizer.success:

                failed_replications += 1

                diagnostic["Error"] = (
                    "Optimizer did not converge."
                )

            else:

                diagnostic["Converged"] = True

                # ---------------------------------------------------
                # 3. Extract standardized parameters.
                # ---------------------------------------------------

                bootstrap_parameters = bootstrap_model.inspect(
                    std_est=True
                )

                # ---------------------------------------------------
                # 4. Evaluate solution admissibility.
                # ---------------------------------------------------

                admissibility = check_bootstrap_admissibility(
                    bootstrap_parameters
                )

                diagnostic.update(
                    admissibility
                )

                if not diagnostic["Admissible"]:
                    inadmissible_replications += 1

                # ---------------------------------------------------
                # 5. Extract standardized structural coefficients.
                # ---------------------------------------------------

                beta_org = get_path(
                    bootstrap_parameters,
                    "TRUST",
                    "ORG"
                )

                beta_env = get_path(
                    bootstrap_parameters,
                    "TRUST",
                    "ENV"
                )

                # ---------------------------------------------------
                # 6. Validate structural coefficient values.
                # ---------------------------------------------------

                if (
                    not np.isfinite(beta_org)
                    or not np.isfinite(beta_env)
                ):

                    diagnostic["Non_Finite_Estimates"] = True
                    diagnostic["Admissible"] = False

                    diagnostic["Error"] = (
                        "Non-finite structural coefficient."
                    )

                    failed_replications += 1

                else:

                    # Preserve converged estimates regardless of
                    # admissibility for transparent comparison.

                    bootstrap_results.append({
                        "Replication": replication_id,
                        "ORG_to_TRUST": beta_org,
                        "ENV_to_TRUST": beta_env,
                        "Admissible": diagnostic["Admissible"]
                    })

        except Exception as error:

            failed_replications += 1

            diagnostic["Admissible"] = False

            diagnostic["Error"] = (
                f"{type(error).__name__}: {str(error)[:200]}"
            )

        # -----------------------------------------------------------
        # 7. Store diagnostic record.
        # -----------------------------------------------------------

        bootstrap_diagnostics.append(
            diagnostic
        )

        # -----------------------------------------------------------
        # 8. Update progress bar.
        # -----------------------------------------------------------

        progress.update(1)

        progress.set_postfix(
            converged=sum(
                row["Converged"]
                for row in bootstrap_diagnostics
            ),
            admissible=sum(
                row["Admissible"]
                for row in bootstrap_diagnostics
            ),
            failed=failed_replications,
            refresh=False
        )


# =====================================================================
# SECTION 11B: BOOTSTRAP ADMISSIBILITY DIAGNOSTICS
# =====================================================================

diagnostics_df = pd.DataFrame(
    bootstrap_diagnostics
)

bootstrap_df = pd.DataFrame(
    bootstrap_results
)

successful_replications = len(
    bootstrap_df
)

admissible_df = bootstrap_df[
    bootstrap_df["Admissible"]
].copy()

admissible_replications = len(
    admissible_df
)

diagnostic_summary = pd.DataFrame([{
    "Requested_Replications": BOOTSTRAP_REPLICATIONS,
    "Converged_Replications": int(
        diagnostics_df["Converged"].sum()
    ),
    "Usable_Coefficient_Replications": successful_replications,
    "Failed_Replications": failed_replications,
    "Inadmissible_Replications": int(
        (
            diagnostics_df["Converged"]
            &
            ~diagnostics_df["Admissible"]
        ).sum()
    ),
    "Non_Finite_Estimates": int(
        diagnostics_df["Non_Finite_Estimates"].sum()
    ),
    "Negative_Variance": int(
        diagnostics_df["Negative_Variance"].sum()
    ),
    "Invalid_Latent_Correlation": int(
        diagnostics_df["Invalid_Latent_Correlation"].sum()
    ),
    "Admissible_Replications": admissible_replications
}])

# ---------------------------------------------------------------------
# Export detailed diagnostics.
# ---------------------------------------------------------------------

diagnostics_df.to_csv(
    OUTPUT_DIR / "bootstrap_admissibility_diagnostics.csv",
    index=False
)

# ---------------------------------------------------------------------
# Export diagnostic summary.
# ---------------------------------------------------------------------

diagnostic_summary.to_csv(
    OUTPUT_DIR / "bootstrap_admissibility_summary.csv",
    index=False
)


# =====================================================================
# SECTION 11C: CALCULATE 95% BOOTSTRAP CONFIDENCE INTERVALS
# =====================================================================

if successful_replications < 1000:

    raise RuntimeError(
        "Insufficient successful bootstrap replications. "
        "Review convergence and estimation stability."
    )

alpha = 1 - CONFIDENCE_LEVEL

confidence_interval_results = []

# ---------------------------------------------------------------------
# Calculate confidence intervals from all usable estimates and
# separately from admissible solutions.
#
# These are diagnostic comparisons. The admissible-only intervals
# should not automatically replace the original intervals.
# ---------------------------------------------------------------------

for hypothesis, predictor, column in [
    ("H1", "ORG", "ORG_to_TRUST"),
    ("H2", "ENV", "ENV_to_TRUST")
]:

    original_beta = get_path(
        primary_parameters,
        "TRUST",
        predictor
    )

    # ---------------------------------------------------------------
    # Original percentile interval using all usable estimates.
    # ---------------------------------------------------------------

    all_estimates = bootstrap_df[
        column
    ].to_numpy()

    all_ci_lower = np.quantile(
        all_estimates,
        alpha / 2
    )

    all_ci_upper = np.quantile(
        all_estimates,
        1 - alpha / 2
    )

    # ---------------------------------------------------------------
    # Diagnostic interval using admissible solutions only.
    # ---------------------------------------------------------------

    if admissible_replications >= 1000:

        admissible_estimates = admissible_df[
            column
        ].to_numpy()

        admissible_ci_lower = np.quantile(
            admissible_estimates,
            alpha / 2
        )

        admissible_ci_upper = np.quantile(
            admissible_estimates,
            1 - alpha / 2
        )

    else:

        admissible_ci_lower = np.nan
        admissible_ci_upper = np.nan

    confidence_interval_results.append({
        "Hypothesis": hypothesis,
        "Predictor": predictor,
        "Outcome": "TRUST",
        "Standardized_Beta": original_beta,
        "All_CI_95_Lower": all_ci_lower,
        "All_CI_95_Upper": all_ci_upper,
        "Admissible_CI_95_Lower": admissible_ci_lower,
        "Admissible_CI_95_Upper": admissible_ci_upper,
        "All_Usable_Replications": successful_replications,
        "Admissible_Replications": admissible_replications
    })

confidence_intervals = pd.DataFrame(
    confidence_interval_results
)


# =====================================================================
# SECTION 11D: EXPORT BOOTSTRAP RESULTS
# =====================================================================

# ---------------------------------------------------------------------
# Export all usable bootstrap estimates.
# ---------------------------------------------------------------------

bootstrap_df.to_csv(
    OUTPUT_DIR / "bootstrap_structural_estimates.csv",
    index=False
)

# ---------------------------------------------------------------------
# Export admissible bootstrap estimates separately.
# ---------------------------------------------------------------------

admissible_df.to_csv(
    OUTPUT_DIR / "bootstrap_admissible_estimates.csv",
    index=False
)

# ---------------------------------------------------------------------
# Export confidence interval comparison.
# ---------------------------------------------------------------------

confidence_intervals.to_csv(
    OUTPUT_DIR / "bootstrap_confidence_interval_comparison.csv",
    index=False
)

# ---------------------------------------------------------------------
# Preserve the original confidence interval output format.
# ---------------------------------------------------------------------

primary_ci = confidence_intervals[[
    "Hypothesis",
    "Predictor",
    "Outcome",
    "Standardized_Beta",
    "All_CI_95_Lower",
    "All_CI_95_Upper",
    "All_Usable_Replications"
]].copy()

primary_ci.columns = [
    "Hypothesis",
    "Predictor",
    "Outcome",
    "Standardized_Beta",
    "CI_95_Lower",
    "CI_95_Upper",
    "Bootstrap_Replications"
]

primary_ci.to_csv(
    OUTPUT_DIR / "primary_structural_confidence_intervals.csv",
    index=False
)


# =====================================================================
# SECTION 11E: DISPLAY FINAL BOOTSTRAP SUMMARY
# =====================================================================

print("\n" + "=" * 70)
print("BOOTSTRAP ADMISSIBILITY SUMMARY")
print("=" * 70)

print(
    diagnostic_summary.to_string(index=False)
)

print("\n" + "=" * 70)
print("95% BOOTSTRAP CONFIDENCE INTERVALS")
print("=" * 70)

print(
    confidence_intervals.round(4).to_string(
        index=False
    )
)

print("\nExported files:")

for filename in [
    "bootstrap_admissibility_diagnostics.csv",
    "bootstrap_admissibility_summary.csv",
    "bootstrap_structural_estimates.csv",
    "bootstrap_admissible_estimates.csv",
    "bootstrap_confidence_interval_comparison.csv",
    "primary_structural_confidence_intervals.csv"
]:

    print(
        OUTPUT_DIR / filename
    )

print("\nBootstrap analysis completed.")
print("=" * 70)


# =====================================================================
# SECTION 12: RESPONSE-PATTERN SENSITIVITY
# =====================================================================

# Identify respondents who selected the same response category
# across all 31 primary indicators.

uniform_response = (
    primary_data.nunique(axis=1) == 1
)

response_flags = pd.DataFrame({

    "Response_ID": np.arange(
        1,
        SAMPLE_SIZE + 1
    ),

    "Uniform_Response": uniform_response

})

response_flags.to_csv(
    OUTPUT_DIR / "response_pattern_flags.csv",
    index=False
)

sensitivity_data = primary_data.loc[
    ~uniform_response
].copy()

(
    response_model,
    response_parameters,
    response_fit
) = estimate_model(
    "Sensitivity_Response_Patterns",
    primary_specification,
    sensitivity_data
)

response_structural = extract_structural_results(
    response_parameters
)


# =====================================================================
# SECTION 13: MEASUREMENT SENSITIVITY
# =====================================================================

# Exclude two predictor indicators explicitly referencing Trust.

measurement_constructs = {

    construct: indicators.copy()

    for construct, indicators in CONSTRUCTS.items()

}

measurement_constructs["UPDINT"].remove("UPDINT5")

measurement_constructs["CYBERCL"].remove("CYBERCL3")

measurement_items = [

    item

    for indicators in measurement_constructs.values()

    for item in indicators

]

measurement_data = data[
    measurement_items
].copy()

measurement_specification = build_higher_order_model(
    measurement_constructs
)

(
    measurement_model,
    measurement_parameters,
    measurement_fit
) = estimate_model(
    "Sensitivity_Trust_Wording",
    measurement_specification,
    measurement_data
)

measurement_structural = extract_structural_results(
    measurement_parameters
)


# =====================================================================
# SECTION 13A: AUTOMATIC CR AND AVE SENSITIVITY COMPARISON
# =====================================================================

# Purpose:
# Compare composite reliability (CR) and average variance extracted
# (AVE) between the primary 31-indicator model and the reduced
# 29-indicator model excluding UPDINT5 and CYBERCL3.
#
# The calculations use standardized factor loadings obtained
# directly from the estimated SEM models.
#
# CR = (sum of standardized loadings)^2 /
#      [(sum of standardized loadings)^2 + sum(1 - loading^2)]
#
# AVE = mean(standardized loading^2)
#
# The primary and reduced models use the same 404 respondents.


# Calculate reliability and AVE for the reduced model.

measurement_reliability = calculate_reliability_ave(
    measurement_parameters,
    measurement_constructs
)

# Export complete reduced-model reliability results.

measurement_reliability.to_csv(
    OUTPUT_DIR / "sensitivity_trust_wording_reliability_ave.csv",
    index=False
)


# Add model labels.

primary_reliability_comparison = primary_reliability.copy()

primary_reliability_comparison.insert(
    0,
    "Model",
    "Primary_31"
)

measurement_reliability_comparison = measurement_reliability.copy()

measurement_reliability_comparison.insert(
    0,
    "Model",
    "Sensitivity_29"
)


# Combine reliability and AVE results for all first-order constructs.

reliability_comparison = pd.concat(
    [
        primary_reliability_comparison,
        measurement_reliability_comparison
    ],
    ignore_index=True
)


# Export complete reliability comparison.

reliability_comparison.to_csv(
    OUTPUT_DIR / "reliability_ave_model_comparison.csv",
    index=False
)


# Extract the two constructs affected by indicator exclusion.

affected_constructs = [
    "UPDINT",
    "CYBERCL"
]

affected_comparison = reliability_comparison[
    reliability_comparison["Construct"].isin(
        affected_constructs
    )
].copy()


# Export targeted comparison.

affected_comparison.to_csv(
    OUTPUT_DIR / "trust_wording_cr_ave_comparison.csv",
    index=False
)


# Calculate differences between the reduced and primary models.

primary_values = (
    primary_reliability
    .set_index("Construct")
)

reduced_values = (
    measurement_reliability
    .set_index("Construct")
)

difference_results = []

for construct in affected_constructs:

    primary_cr = float(
        primary_values.loc[construct, "CR"]
    )

    reduced_cr = float(
        reduced_values.loc[construct, "CR"]
    )

    primary_ave = float(
        primary_values.loc[construct, "AVE"]
    )

    reduced_ave = float(
        reduced_values.loc[construct, "AVE"]
    )

    difference_results.append({

        "Construct": construct,

        "Primary_CR": primary_cr,

        "Reduced_CR": reduced_cr,

        "CR_Change": reduced_cr - primary_cr,

        "Primary_AVE": primary_ave,

        "Reduced_AVE": reduced_ave,

        "AVE_Change": reduced_ave - primary_ave

    })


difference_table = pd.DataFrame(
    difference_results
)

difference_table.to_csv(
    OUTPUT_DIR / "trust_wording_reliability_changes.csv",
    index=False
)


# Display results in the console.

print("\n" + "=" * 70)

print("CR AND AVE MEASUREMENT SENSITIVITY COMPARISON")

print("=" * 70)

print(
    affected_comparison.round(4).to_string(
        index=False
    )
)

print("\nChanges relative to the primary model:")

print(
    difference_table.round(4).to_string(
        index=False
    )
)

# =====================================================================
# SECTION 14: TRANS4 SENSITIVITY
# =====================================================================

# Evaluate the inclusion of TRANS4 in Vendor Transparency.

trans4_constructs = {

    construct: indicators.copy()

    for construct, indicators in CONSTRUCTS.items()

}

trans4_constructs["TRANS"].append("TRANS4")

trans4_items = [

    item

    for indicators in trans4_constructs.values()

    for item in indicators

]

trans4_data = data[
    trans4_items
].copy()

trans4_specification = build_higher_order_model(
    trans4_constructs
)

(
    trans4_model,
    trans4_parameters,
    trans4_fit
) = estimate_model(
    "Sensitivity_TRANS4",
    trans4_specification,
    trans4_data
)

trans4_structural = extract_structural_results(
    trans4_parameters
)

trans4_reliability = calculate_reliability_ave(
    trans4_parameters,
    trans4_constructs
)

trans4_reliability.to_csv(
    OUTPUT_DIR / "trans4_reliability_ave.csv",
    index=False
)


# =====================================================================
# SECTION 15: ALTERNATIVE MODEL COMPARISON
# =====================================================================

measurement_spec = "\n".join(

    construct + " =~ " + " + ".join(indicators)

    for construct, indicators in CONSTRUCTS.items()

)

# General higher-order factor.

general_specification = measurement_spec + """

SECURITY =~ TRANS + UPDINT + GOV + REG + STD + ECOINT + CYBERCL

TRUST ~ SECURITY

"""

# Correlated first-order factors.

predictors = [

    construct

    for construct in CONSTRUCTS

    if construct != "TRUST"

]

first_order_paths = (
    "TRUST ~ " + " + ".join(predictors)
)

covariances = "\n".join(

    a + " ~~ " + b

    for i, a in enumerate(predictors)

    for b in predictors[i + 1:]

)

first_order_specification = (

    measurement_spec
    + "\n"
    + first_order_paths
    + "\n"
    + covariances

)

(
    general_model,
    general_parameters,
    general_fit
) = estimate_model(
    "Alternative_General_Factor",
    general_specification,
    primary_data
)

(
    first_order_model,
    first_order_parameters,
    first_order_fit
) = estimate_model(
    "Alternative_First_Order",
    first_order_specification,
    primary_data
)


# =====================================================================
# SECTION 16: CONSOLIDATED MODEL COMPARISON
# =====================================================================

all_fit_results = [

    primary_fit,
    response_fit,
    measurement_fit,
    trans4_fit,
    general_fit,
    first_order_fit

]

pd.DataFrame(
    all_fit_results
).to_csv(
    OUTPUT_DIR / "all_model_fit_comparison.csv",
    index=False
)

# Compare structural coefficients for models sharing
# the same two-predictor higher-order specification.

structural_comparison = []

for name, fit_result, structural in [

    ("Primary_Model_31", primary_fit, primary_structural),

    (
        "Sensitivity_Response_Patterns",
        response_fit,
        response_structural
    ),

    (
        "Sensitivity_Trust_Wording",
        measurement_fit,
        measurement_structural
    ),

    (
        "Sensitivity_TRANS4",
        trans4_fit,
        trans4_structural
    )

]:

    structural_comparison.append({

        "Model": name,

        "N": fit_result["N"],

        "Indicators": fit_result["Indicators"],

        **structural

    })

pd.DataFrame(
    structural_comparison
).to_csv(
    OUTPUT_DIR / "structural_sensitivity_comparison.csv",
    index=False
)


# =====================================================================
# SECTION 17: FINAL SUMMARY
# =====================================================================

print("\n" + "=" * 70)

print("FINAL ANALYSIS COMPLETED")

print("=" * 70)

print(f"Sample size: {SAMPLE_SIZE}")

print(f"Primary indicators: {len(primary_items)}")

print(
    f"Uniform-response observations: "
    f"{int(uniform_response.sum())}"
)

print(
    f"Response sensitivity sample: "
    f"{len(sensitivity_data)}"
)

print("\nPrimary structural results:")

for name, value in primary_structural.items():

    print(
        f"{name}: {value:.4f}"
    )

print("\nOutput directory:")

print(OUTPUT_DIR)

print("=" * 70)
