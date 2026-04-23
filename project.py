import numpy as np
import pandas as pd

# Setting seed for reproducibility (this is for you, Ibrahim)
np.random.seed(42)


def awds_core_logic(data, total_sample_size, strata_column, decay_rate=0.005):
    """
    Adaptive Weighted-Drift Sampling (AWDS) Logic:
    1. Stratify: Maintain population proportions across groups.
    2. Weight: Apply exponential decay to prioritize recent data.
    3. Sample: Execute weighted random selection within each stratum.
    """

    # Generating Weights based on Time-Drift (Recency)
    indices = np.arange(len(data))
    weights = np.exp(decay_rate * indices)
    data['drift_weight'] = weights / weights.sum()

    # Stratified Sampling with Weighted Probabilities
    def weighted_stratified_sample(group):
        # Calculate proportional n for this group
        n = int(np.round(total_sample_size * (len(group) / len(data))))

        # Robustness Checks
        if n == 0:
            return group.iloc[0:0]

        n = min(n, len(group))  # Preventing errors if stratum is smaller than n

        return group.sample(n=n, weights='drift_weight', replace=False)

    # Applying logic across strata (e.g., IP Regions or Traffic Types)
    sample = data.groupby(strata_column, group_keys=False).apply(weighted_stratified_sample)

    return sample.drop(columns=['drift_weight'])


# Main function stuff
# Generating a dataset of 1000 values as per requirements
df = pd.DataFrame({
    'log_id': range(1000),
    'traffic_type': np.random.choice(['User', 'Admin', 'IoT'], 1000),
    'threat_score': np.random.uniform(0, 1, 1000)
})

final_sample = awds_core_logic(df, total_sample_size=100, strata_column='traffic_type')

print(f"Sample generated. Total entries: {len(final_sample)}")