# P5 · Forecast horizons and trading costs

## Internal protocol · 2026-12-30, before scoring

**Synthetic primary test.** Use 2,048 independent paths, seed 42. Follow [v1](RESULTS.md) for the 20-day contract, dynamics, risk, impact, carry and flat boundaries. Include one-way fees of 0/5/10/20 bp in each optimization. Add independent Gaussian errors to both initial states, scaled by 0, 1 or 2 times their respective stationary standard deviations. Hold the errors and realized paths fixed across policies and fees. Compare known state, raw estimate, Gaussian posterior mean (shrink by 1/(1+scale²)), constant holding based on that posterior, and cash. Also compare known state with constant holding under the same information and with squared decay coefficients as in v1.

Primary contrast is shrunk minus raw realized risk-adjusted utility at scale 1 and 10 bp, paired by path. Require a positive lower 95% normal-approximation bound to claim a reliable gain under this generator. Report cash and fixed comparisons separately. Intervals cover Monte Carlo uncertainty only. The risk matrix is shared and excludes extra uncertainty about the initial state. Check stationarity, dual feasibility and a pathwise primal-dual gap at most 1e-10 in decimal units. No fitted hyperparameters.

**Historical diagnostic.** Verify the local P1 dev_v1 release only (1990–2009). Fix month-end F01, F02, F10, F15, F23 and F91 on the six-score intersection before observing outcomes. Use next-close entry and horizons 1, 2, 5, 10, 20, 40, 60 sessions. Recover disjoint simple returns by gross-return ratios. Within each date require at least 100 stocks with all scores and usable endpoints for paired Spearman IC. Form equal-weight quintiles from scores before label checks. Invalidate a diagnostic spread if a held name lacks an endpoint, then align valid months across all six factors and intervals. Use average ranks, no arbitrary tie breaks. Report Q5 minus Q1 segment return divided by trading days in bp, without reinvestment inside a segment. These summaries measure responses, not executed strategies.

Average months equally. Use 2,000 six-month moving block draws over calendar positions, seed 42, for the first versus last daily spread difference. Fit no half-life if either mean IC or daily spread changes sign, fails to stay positive or rises across segments. A pass would only warrant a separate exponential fit. No trading inference, causal attribution, tuning, or review-period use.

## Simulation outcome

**At 10 bp and one unit of state noise, shrinkage improved utility over the unadjusted estimate by 8.21 bp [2.86, 13.56] per 20-day path.** Turnover fell from 0.977 to 0.283 and net payoff fell from 15.35 to 6.98 bp. Lower risk penalties explain the utility gain. Against the constant position using the same posterior, the difference was −0.15 bp [−1.07, 0.76]. The simpler policy remains competitive.

With known state at 10 bp, flexible minus fixed was +1.15 bp [−0.68, 2.97] and known minus too fast was +0.84 bp [−1.46, 3.13]. The stable ranking seen in v1 did not recur. Fee treatment, sample size and realized shocks all changed, so these comparisons alone cannot isolate the cause. Under known dynamics the conditional objective includes the fixed policy as a feasible choice. Its optimized expected advantage is nonnegative by construction, while realized differences can be negative. At double noise and 10 bp even the shrunk policy's interval against cash includes zero.

### Paired differences in utility (bp)

| One-way bp | Noise scale | Shrunk minus raw | Shrunk minus fixed |
|---:|---:|---:|---:|
| 0 | 0 | 0.00 [0.00, 0.00] | 6.73 [2.37, 11.09] |
| 0 | 1 | 7.76 [2.11, 13.40] | 3.61 [0.52, 6.70] |
| 0 | 2 | 53.45 [39.11, 67.79] | 1.57 [-0.38, 3.51] |
| 5 | 0 | 0.00 [0.00, 0.00] | 2.71 [-0.04, 5.46] |
| 5 | 1 | 7.74 [2.18, 13.29] | 0.34 [-1.28, 1.97] |
| 5 | 2 | 53.63 [39.56, 67.71] | -0.11 [-0.83, 0.62] |
| 10 | 0 | 0.00 [0.00, 0.00] | 1.15 [-0.68, 2.97] |
| 10 | 1 | 8.21 [2.86, 13.56] | -0.15 [-1.07, 0.76] |
| 10 | 2 | 51.91 [38.35, 65.47] | -0.18 [-0.48, 0.12] |
| 20 | 0 | 0.00 [0.00, 0.00] | 0.50 [-0.38, 1.37] |
| 20 | 1 | 7.05 [2.12, 11.99] | -0.04 [-0.31, 0.23] |
| 20 | 2 | 47.58 [35.01, 60.15] | 0.02 [-0.02, 0.07] |

### Accounting by policy

One row per distinct policy setting. At zero noise, raw and shrunk coincide with known, and fixed coincides with fixedKnown. Cash has zero turnover, cost, payoff and utility in every cell. Turnover sums absolute trades including both boundaries. Cost includes impact, carry and proportional fees. Values after turnover are in bp per 20-day path.

| Fee | Noise | Policy | Turnover | Cost | Net payoff | Utility vs cash [95%] |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | known | 1.650 | 1.81 | 34.87 | 18.54 [10.54, 26.55] |
| 0 | 0 | fixedKnown | 0.529 | 0.77 | 23.37 | 11.81 [5.18, 18.44] |
| 0 | 0 | fast | 1.598 | 1.54 | 27.11 | 17.24 [10.93, 23.55] |
| 0 | 1 | raw | 2.364 | 3.64 | 35.23 | 2.61 [-8.64, 13.87] |
| 0 | 1 | shrunk | 1.182 | 0.91 | 18.53 | 10.37 [4.73, 16.02] |
| 0 | 1 | fixed | 0.375 | 0.38 | 12.51 | 6.76 [1.99, 11.54] |
| 0 | 2 | raw | 3.721 | 9.01 | 32.07 | -48.83 [-66.60, -31.06] |
| 0 | 2 | shrunk | 0.744 | 0.36 | 7.86 | 4.62 [1.10, 8.14] |
| 0 | 2 | fixed | 0.237 | 0.15 | 5.33 | 3.05 [0.02, 6.08] |
| 5 | 0 | known | 0.841 | 5.12 | 23.72 | 12.33 [5.67, 18.99] |
| 5 | 0 | fixedKnown | 0.444 | 2.84 | 18.91 | 9.62 [3.68, 15.56] |
| 5 | 0 | fast | 0.681 | 3.95 | 17.01 | 11.43 [6.70, 16.16] |
| 5 | 1 | raw | 1.413 | 9.21 | 22.82 | -2.21 [-12.02, 7.60] |
| 5 | 1 | shrunk | 0.489 | 2.81 | 10.49 | 5.53 [1.14, 9.91] |
| 5 | 1 | fixed | 0.292 | 1.74 | 9.37 | 5.18 [1.10, 9.27] |
| 5 | 2 | raw | 2.635 | 19.47 | 16.33 | -51.67 [-67.95, -35.38] |
| 5 | 2 | shrunk | 0.220 | 1.20 | 3.49 | 1.97 [-0.46, 4.40] |
| 5 | 2 | fixed | 0.158 | 0.88 | 3.43 | 2.07 [-0.27, 4.41] |
| 10 | 0 | known | 0.536 | 5.94 | 17.28 | 8.91 [3.21, 14.61] |
| 10 | 0 | fixedKnown | 0.369 | 4.18 | 15.15 | 7.77 [2.48, 13.06] |
| 10 | 0 | fast | 0.353 | 3.79 | 11.49 | 8.08 [4.38, 11.77] |
| 10 | 1 | raw | 0.977 | 11.25 | 15.35 | -4.49 [-13.23, 4.25] |
| 10 | 1 | shrunk | 0.283 | 3.05 | 6.98 | 3.72 [0.15, 7.29] |
| 10 | 1 | fixed | 0.222 | 2.42 | 6.86 | 3.88 [0.42, 7.33] |
| 10 | 2 | raw | 2.000 | 24.74 | 7.32 | -50.78 [-65.85, -35.71] |
| 10 | 2 | shrunk | 0.111 | 1.16 | 1.93 | 1.13 [-0.65, 2.91] |
| 10 | 2 | fixed | 0.100 | 1.05 | 2.08 | 1.31 [-0.44, 3.06] |
| 20 | 0 | known | 0.281 | 5.94 | 10.21 | 5.44 [1.13, 9.74] |
| 20 | 0 | fixedKnown | 0.247 | 5.24 | 9.47 | 4.94 [0.80, 9.08] |
| 20 | 0 | fast | 0.135 | 2.79 | 5.62 | 4.26 [1.89, 6.64] |
| 20 | 1 | raw | 0.567 | 12.19 | 7.86 | -5.17 [-12.29, 1.95] |
| 20 | 1 | shrunk | 0.128 | 2.66 | 3.34 | 1.89 [-0.52, 4.29] |
| 20 | 1 | fixed | 0.121 | 2.51 | 3.34 | 1.92 [-0.45, 4.30] |
| 20 | 2 | raw | 1.309 | 29.28 | -3.52 | -47.13 [-60.31, -33.95] |
| 20 | 2 | shrunk | 0.032 | 0.66 | 0.64 | 0.45 [-0.40, 1.30] |
| 20 | 2 | fixed | 0.032 | 0.65 | 0.61 | 0.42 [-0.43, 1.27] |

### Verification and reuse

[Cost solver](cost_policy.py) maximizes the [v1](synthetic.py) quadratic objective less the one-way fee times the L1 norm of position changes. A constant position incurs two trades. For a flexible path, dual prices z are clipped to ±fee. With Q the quadratic penalty matrix and D the change operator, the solution checks Qw = μ − Dᵀz and a gap of fee × ‖Dw‖₁ − zᵀDw ≤ 1e−10. Every reported path passed. No leverage cap or intraperiod updating is modeled.

P6 can call `paired(seed=42, n=256)` for truth, H, observed, forecast noise covariance, realized returns and the risk matrix. Calling the two v1 generators separately with the same seed would reuse innovations. The paired interface preserves P6 forecasts and replaces the realized shocks with a separate stream keyed by [seed, 1]. State estimation errors use [seed, 2]. P6 must also match path count, constraints and information sets before comparing levels.

## Historical responses

**None of the six profiles warranted a single half-life.** The selected course sample contains 127,148 stock-month scores over 238 formations. Of these, 109,111 have all six signals and 108,416 have every required endpoint as well. One formation cannot support the full horizon. IC uses 237 months. Requiring all extreme baskets to have complete endpoints reduces the spread panel by another four months to 233. Basket formation uses the six-score intersection. Future availability affects measurement only. Differences in coverage mean that IC and spread are not exact same-stock replications of each other.

### Mean monthly Spearman IC by segment

| Factor | Day 1 | Day 2 | 3–5 | 6–10 | 11–20 | 21–40 | 41–60 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F01 | .00922 | .01809 | .00952 | .01587 | .02811 | .02073 | .00928 |
| F02 | .02396 | .01740 | .02230 | .01085 | .01064 | .00453 | −.00066 |
| F10 | .00100 | .00539 | .01196 | .01036 | −.00830 | −.01457 | −.01685 |
| F15 | .00284 | .00595 | .01934 | .00863 | .00204 | −.00676 | −.01008 |
| F23 | .00210 | .00622 | .01413 | .01400 | −.00761 | −.01025 | −.01312 |
| F91 | .00217 | −.01076 | −.00560 | −.01234 | .01924 | .01400 | .02206 |

### Gross Q5 minus Q1 per day (bp)

| Factor | Day 1 | Day 2 | 3–5 | 6–10 | 11–20 | 21–40 | 41–60 | First minus last, 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F01 | −12.80 | 4.99 | 2.28 | −0.42 | 1.29 | 1.48 | −0.89 | [−30.85, 7.09] |
| F02 | 10.86 | 14.98 | 7.36 | 3.67 | 2.24 | 1.30 | 0.46 | [−4.18, 23.14] |
| F10 | −25.10 | −17.14 | −4.91 | −3.36 | −6.20 | −6.84 | −6.70 | [−35.69, 0.81] |
| F15 | −17.83 | −13.49 | −0.91 | −1.76 | −3.90 | −4.20 | −5.37 | [−27.75, 0.89] |
| F23 | −23.28 | −17.54 | −3.90 | −1.62 | −6.32 | −6.19 | −6.53 | [−33.14, 2.21] |
| F91 | 16.59 | −2.80 | 1.69 | 3.04 | 7.14 | 4.93 | 5.89 | [−1.34, 21.81] |

F02 has the strongest visual case for an early response that fades after day 2. Every first-minus-last interval spans zero. F15 has positive rank IC through day 20 despite negative spreads, then negative IC. Segment lengths change the signal-to-noise ratio of rank IC. These diagnostics cannot identify continuous daily decay, crowding, or trading speed. Historical members, delistings and adjustments remain unverified. No individual paths or model outputs are included.

## Reproduction

Use Python 3.13 and NumPy. The historical diagnostic additionally requires pandas, PyArrow and the verified local P1 release in a sibling checkout of `alpha-research-inputs`. The synthetic commands require no market data. Eight unit tests passed including the three original checks.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B cost_policy.py
python -B decay_profile.py
python -B -m unittest -v
```
