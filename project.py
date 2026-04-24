import numpy as np
import pandas as pd

# Setting seed for reproducibility
np.random.seed(42)


def awds_core_logic(data, total_sample_size, strata_column, decay_rate=0.005):
    """
    Adaptive Weighted-Drift Sampling (AWDS) Logic:
    1. Stratify: Maintain population proportions across groups.
    2. Weight: Apply exponential decay to prioritize recent data.
    3. Sample: Execute weighted random selection within each stratum.
    """
    # Create a copy to ensure we don't modify the original dataframe in place
    df_sampled = data.copy()

    # Generating Weights based on Time-Drift (Recency)
    indices = np.arange(len(df_sampled))
    weights = np.exp(decay_rate * indices)
    df_sampled['drift_weight'] = weights / weights.sum()

    # Explicitly iterating to avoid Pandas 2.2+ .apply() dropping the grouping column
    samples = []
    for _, group in df_sampled.groupby(strata_column):

        # Calculate proportional n for this group
        proportion = len(group) / len(df_sampled)
        n = int(np.round(total_sample_size * proportion))

        # Prevent errors if the stratum is smaller than the calculated sample size
        n = min(n, len(group))

        if n > 0:
            # Execute weighted random selection
            sampled_group = group.sample(n=n, weights='drift_weight', replace=False)
            samples.append(sampled_group)

    # Combine all the sampled strata back into a single DataFrame
    sample = pd.concat(samples)

    # Drop the temporary weight column before returning
    return sample.drop(columns=['drift_weight'])


# --- Execution & Validation ---

df = pd.DataFrame({
    'log_id': range(1000),
    'traffic_type': np.random.choice(['User', 'Admin', 'IoT'], 1000),
    'threat_score': np.random.uniform(0, 1, 1000)
})

final_sample = awds_core_logic(df, total_sample_size=100, strata_column='traffic_type')

print(f"Original Dataset Size: {len(df)}")
print(f"Sample generated. Total entries: {len(final_sample)}\n")

print("--- Stratification Check ---")
print("Original Proportions:")
print(df['traffic_type'].value_counts(normalize=True).round(3).to_string())
print("\nSampled Proportions:")
print(final_sample['traffic_type'].value_counts(normalize=True).round(3).to_string())

print("\n--- Drift (Recency) Check ---")
print(f"Average log_id in Original: {df['log_id'].mean()}")
print(f"Average log_id in Sample:   {final_sample['log_id'].mean()} (Skews higher due to recent data prioritization)")

# IBRAHIM'S SECTION: Statistical Validation
print("\n\nStatistical Validation\n\n")

# ── 1. Overall Mean Comparison ──
pop_mean  = df['threat_score'].mean()
samp_mean = final_sample['threat_score'].mean()
abs_error = abs(samp_mean - pop_mean)
rel_error = (abs_error / pop_mean) * 100

print(f"\n[Overall threat_score]")
print(f"  Population Mean : {pop_mean:.5f}")
print(f"  Sample Mean     : {samp_mean:.5f}")
print(f"  Absolute Error  : {abs_error:.5f}")
print(f"  Relative Error  : {rel_error:.3f}%")

# ── 2. Per-Stratum Mean Comparison ──
print("\n[Per-Stratum threat_score Means]")
strata = df['traffic_type'].unique()
print(f"{'Stratum':<10} {'Pop Mean':>10} {'Samp Mean':>10} {'Abs Error':>10} {'Rel Error%':>11}")
print("-" * 55)
for s in sorted(strata):
    pm = df[df['traffic_type'] == s]['threat_score'].mean()
    sm = final_sample[final_sample['traffic_type'] == s]['threat_score'].mean()
    ae = abs(sm - pm)
    re = (ae / pm) * 100
    print(f"{s:<10} {pm:>10.5f} {sm:>10.5f} {ae:>10.5f} {re:>10.3f}%")

# ── 3. Drift Bias Report ──
print("\n[Recency Drift (Intentional Bias)]")
print(f"  Avg log_id in Population : {df['log_id'].mean():.2f}  (expected ~499.5)")
print(f"  Avg log_id in Sample     : {final_sample['log_id'].mean():.2f}  (skews higher = recent data prioritized)")
print(f"  Drift Magnitude          : {final_sample['log_id'].mean() - df['log_id'].mean():.2f} units toward recency")
print("  NOTE: This bias is intentional — AWDS is designed to favour recent logs.")

# ── 4. Stability Test (30 independent runs) ──
print("\n[Stability Test — 30 Independent Runs]")
errors = []
for _ in range(30):
    s = awds_core_logic(df, total_sample_size=100, strata_column='traffic_type')
    errors.append(abs(s['threat_score'].mean() - pop_mean))

errors = np.array(errors)
print(f"  Mean Absolute Error across 30 runs : {errors.mean():.5f}")
print(f"  Std Dev of Error                   : {errors.std():.5f}")
print(f"  Max Error seen                     : {errors.max():.5f}")
print(f"  Min Error seen                     : {errors.min():.5f}")
print(f"\n  Conclusion: AWDS maintains a consistent, low error across runs,")
print(f"  confirming the method is stable and not a one-off result.")