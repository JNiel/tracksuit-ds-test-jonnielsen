# Tracksuit Survey Optimisation – Take Home Exercise

This repository contains a Python-based solution for the Tracksuit survey optimisation task. The goal is to design a pre-computed survey policy that minimizes total respondent cost while ensuring a 95% confidence of meeting qualification, time, and representativeness constraints.

## 🧠 Problem Framing

Each month, Tracksuit must deliver **n=200** qualified respondents per category. The optimization challenge arises from:
- **Incidence Rates (IR):** The probability a respondent qualifies for a category.
- **Survey Lengths:** Total time must stay under a **480s (8-minute)** mean limit.
- **Cost Efficiency:** Grouping categories into "bundles" to share the cost of a unique respondent.

## 🛠️ The Technical Approach

### 1. Statistical Sample Size Guarantees
We avoid a simple $N = 200/IR$ calculation, which only offers a 50% success rate. Instead, we use the **Normal Approximation to the Binomial Distribution** to calculate a required $N$ that guarantees hit rates.

We solve for $N$ such that:
$$P(X \ge 200) \ge 0.95$$

Using the quadratic formula for the Binomial standard deviation, we find the $N$ required to ensure the 200-person quota falls at the safe end of the probability curve.

### 2. Incidence-Aware Greedy Bundling
To prevent "budget wastage," we group categories with similar Incidence Rates. 
- **Sorting:** We sort categories from lowest to highest IR.
- **Bin Packing:** We fill survey "bundles" until the 480s limit is reached.
- **Bottleneck Sampling:** The total respondents for a bundle is set by the most difficult (lowest IR) category in that group.

By grouping similar IRs, we ensure that high-incidence categories aren't "riding along" with extremely low-incidence ones, which would result in thousands of unnecessary (and costly) extra respondents.

### 3. Validation
A Monte Carlo simulation of 1,000 months was performed to ensure that:
- Every category hits its $n=200$ target in >95% of simulated months.
- The 480s mean time limit is strictly respected.

## 🚀 How to Run

1. Ensure `fake_category_data.csv` is in the root directory.
2. Execute the script:
   ```bash
   python generate_solution.py