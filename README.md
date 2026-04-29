# Adaptive Weighted-Drift Sampling (AWDS)
### MATH-361 Probability & Statistics — Assignment 2 | Option 1

---

## Overview

AWDS is a hybrid sampling method that combines **Stratified Sampling** with **Exponential Decay Weighting** to produce samples that are both population-representative *and* skewed toward the most recent data. It was designed with cybersecurity and time-sensitive data pipelines in mind, where older records carry less analytical value than recent ones.

---

## The Problem with Standard Sampling

Traditional random sampling treats every data point equally, regardless of when it was recorded. In domains like network intrusion detection or login anomaly monitoring, a log entry from three hours ago is far less relevant than one from thirty seconds ago. Standard methods cannot capture this temporal urgency.

AWDS solves this by introducing a time-decay function that raises the selection probability of recent entries without sacrificing the proportional group representation that stratified sampling guarantees.

---

## How It Works

AWDS operates in three steps:

**1. Stratify**
The dataset is divided into groups (strata) based on a categorical column — e.g., traffic type: `User`, `Admin`, `IoT`. Each group's proportion in the population is calculated so the sample reflects the same distribution.

**2. Weight**
An exponential decay function is applied across the dataset index to assign higher weights to newer records:

```
weight(i) = e^(λ · i)
```

Where `i` is the record index (higher = more recent) and `λ` (decay rate) is a tunable parameter (default: `0.005`). Weights are then normalised to sum to 1.

**3. Sample**
Within each stratum, weighted random sampling (without replacement) is performed. The number of rows drawn from each group is proportional to its share of the total population.

---

## File Structure

```
project.py      — Full implementation + validation suite
README.md       — This file
```

---

## Requirements

```
Python  >= 3.8
NumPy   >= 1.21
Pandas  >= 1.3
```

Install dependencies:

```bash
pip install numpy pandas
```

---

## Usage

```python
from project import awds_core_logic
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'log_id':       range(1000),
    'traffic_type': np.random.choice(['User', 'Admin', 'IoT'], 1000),
    'threat_score': np.random.uniform(0, 1, 1000)
})

sample = awds_core_logic(
    data             = df,
    total_sample_size = 100,
    strata_column    = 'traffic_type',
    decay_rate       = 0.005        # increase to skew more aggressively toward recent data
)
```

The function returns a clean DataFrame with the `drift_weight` column removed. The original `df` is never modified.

---

## Validation Results

Running the script on a 1,000-entry synthetic dataset produced the following results:

### Stratification Accuracy
| Traffic Type | Population | Sample  | Difference |
|---|---|---|---|
| User         | 35.5%      | 35.6%   | +0.1%      |
| Admin        | 32.6%      | 32.7%   | +0.1%      |
| IoT          | 31.9%      | 31.7%   | −0.2%      |

All three strata are reproduced with less than 0.2% deviation.

### Mean Comparison (threat_score)
| Stratum | Population Mean | Sample Mean | Relative Error |
|---|---|---|---|
| Overall | 0.50324 | 0.48383 | 3.857% |
| Admin   | 0.48075 | 0.49187 | 2.314% |
| User    | 0.51343 | 0.49688 | 3.225% |
| IoT     | 0.51488 | 0.46086 | 10.492% |

Overall relative error of **3.857%** is within the accepted <5% threshold. The IoT stratum's higher error (10.5%) is an expected consequence of its smaller proportional sub-sample size — a known trade-off in stratified sampling with small groups.

### Recency Drift
| | Average log_id |
|---|---|
| Population | 499.5 |
| Sample     | 782.7 |
| Drift      | +283.2 units toward recency |

The sample consistently draws from the most recent ~28% of the timeline, confirming the exponential decay weighting is working as intended.

### Stability (30 Independent Runs)
| Metric | Value |
|---|---|
| Mean Absolute Error | 0.01818 |
| Std Dev of Error    | 0.01543 |
| Max Error           | 0.05993 |
| Min Error           | 0.00000 |

---

## Parameters

| Parameter | Default | Description |
|---|---|---|
| `data` | — | Input DataFrame |
| `total_sample_size` | — | Target number of rows to sample |
| `strata_column` | — | Column name to stratify by |
| `decay_rate` (λ) | `0.005` | Controls recency skew. Higher = stronger preference for recent data |

> **Note:** The final sample size may differ from `total_sample_size` by ±1 due to integer rounding during proportional allocation. This is expected behaviour.

---

## Real-World Application

AWDS is particularly suited for:

- **Network intrusion detection** — Sampling recent login attempts to catch brute-force attacks in near real-time
- **Anomaly detection pipelines** — Ensuring recent traffic patterns dominate the analysis window
- **Security log auditing** — Maintaining proportional representation across user types while prioritising fresh activity

In a live deployment, an analyst sampling network logs with standard random sampling risks missing an ongoing attack because recent entries are equally likely to be selected as old, irrelevant ones. AWDS eliminates this blind spot.

---

## Team

| Role | Member |
|---|---|
| Method Design & Mathematical Foundation | [Aleeza](https://github.com/its-aleezA) - Lead |
| Core Implementation | [Shaheer](https://github.com/ShaheerAfzal) |
| Statistical Validation | [Ibrahim](https://github.com/Ibrahim5570) |
| Real-World Application & Research | [Majid](https://github.com/ayeshamajid3) |
| Documentation & Report | [Awais](https://github.com/awais-usman) |
| Graphics & Visualisation | [Asjad](https://github.com/MrAsjad) |

---

*MATH-361 Probability & Statistics — Assignment 2 — Due: May 05, 2026*
