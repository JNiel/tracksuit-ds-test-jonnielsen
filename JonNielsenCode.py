import pandas as pd
import numpy as np
import math
from scipy.stats import norm


def calculate_required_n(target_q, ir, confidence=0.95):
    """
    Calculates the required N to ensure we hit target_q qualified
    respondents at a specific confidence level using the Normal
    approximation to the Binomial distribution.
    """
    if ir <= 0: return float('inf')
    if ir >= 1.0: return target_q

    # z-score for the desired confidence (e.g., 1.645 for 95%)
    z = norm.ppf(confidence)

    # We solve: Np - z * sqrt(N * p * (1 - p)) = target_q
    # This is a quadratic equation in terms of y = sqrt(N)
    # p*y^2 - (z * sqrt(p*(1-p)))*y - target_q = 0
    a = ir
    b = -z * math.sqrt(ir * (1 - ir))
    c = -target_q

    # Quadratic formula: y = (-b + sqrt(b^2 - 4ac)) / 2a
    y = (-b + math.sqrt(b ** 2 - 4 * a * c)) / (2 * a)
    return math.ceil(y ** 2)


def generate_optimized_policy(input_csv):
    # 1. Configuration
    TIME_LIMIT = 480  # seconds
    TARGET_Q = 200  # qualified respondents per month
    CONFIDENCE = 0.95  # probability of hitting target

    # 2. Load and Sort
    # Sorting by incidence rate is the "secret sauce": it ensures categories
    # with similar sampling needs are bundled together, minimizing wastage.
    df = pd.read_csv(input_csv)
    df_sorted = df.sort_values('incidence_rate').copy()

    # 3. Greedy Bin Packing
    bundles = []
    current_bundle = []
    current_time = 0

    for _, row in df_sorted.iterrows():
        if current_time + row['category_length_seconds'] <= TIME_LIMIT:
            current_bundle.append(row.to_dict())
            current_time += row['category_length_seconds']
        else:
            bundles.append(current_bundle)
            current_bundle = [row.to_dict()]
            current_time = row['category_length_seconds']
    if current_bundle:
        bundles.append(current_bundle)

    # 4. Finalize Policy and Calculate N per bundle
    policy_data = []
    for i, b_cats in enumerate(bundles):
        # The bundle's N is determined by its most restrictive (lowest IR) category
        req_ns = [calculate_required_n(TARGET_Q, c['incidence_rate'], CONFIDENCE) for c in b_cats]
        n_bundle = max(req_ns)

        b_length = sum(cat['category_length_seconds'] for cat in b_cats)
        for c in b_cats:
            policy_data.append({
                'bundle_id': i + 1,
                'n_bundle_respondents': n_bundle,
                'bundle_total_length': b_length,
                'category_id': c['category_id'],
                'category_name': c['category_name'],
                'incidence_rate': c['incidence_rate']
            })

    policy_df = pd.DataFrame(policy_data)
    policy_df.to_csv('optimized_survey_policy.csv', index=False)
    return policy_df


def run_simulation(policy_df, target_q=200, iterations=1000):
    # Validates the policy by simulating 1000 months of surveying
    all_sim_results = []
    for _ in range(iterations):
        cat_counts = {}
        for _, row in policy_df.iterrows():
            # Stochastic simulation of qualified respondents
            qualified = np.random.binomial(row['n_bundle_respondents'], row['incidence_rate'])
            cat_counts[row['category_id']] = qualified
        all_sim_results.append(cat_counts)

    sim_df = pd.DataFrame(all_sim_results)
    summary = sim_df.describe().T
    summary['target_met_rate'] = (sim_df >= target_q).mean()
    summary.to_csv('validation_results.csv')
    return summary


# Usage
policy = generate_optimized_policy('fake_category_data.csv')
validation = run_simulation(policy)