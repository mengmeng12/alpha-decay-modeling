# P5 · Simulating errors in alpha decay

**2026-12-29 · Simulation v1.** We generated 8,192 independent 20-day paths with seed 42. A single-asset contract pays linearly on daily log returns and starts and ends flat. The strategy observes only the initial state of each path.

The primary comparison is paired utility under known decay minus utility under decay estimated too fast, at a one-way fee of 10 bp. Report a mean and a normal-approximation 95% interval across independent paths. Require a positive lower bound to claim a stable advantage. Slow decay estimates, fixed holdings and one-way fees of 0, 5 and 20 bp are diagnostics.

## Design

Two independent stationary AR(1) states have coefficients 0.45 and 0.94 and standard deviations of 10 and 6 bp, respectively. Each daily return is the sum of both states and independent noise with a standard deviation of 100 bp. Given the initial states, the conditional mean on day h is the sum of each initial value multiplied by its coefficient raised to h−1. The fast estimate squares each coefficient. The slow estimate takes its square root. All policies share the true conditional return covariance Σ.

Choose the entire holdings path w on day one. Net return equals cumulative contract payoff less three costs. Impact is 1 bp times the sum of squared trades. Carry is 0.25 bp times the sum of squared positions. The proportional fee applies to absolute traded notional, including entry and liquidation. The contract uses fixed notional units with daily settlement and no equity-weight drift. Utility equals net return minus 5 wᵀΣw.

Each policy maximizes its own expected utility at zero proportional fees. The fixed policy maintains a constant position throughout the holding period. We freeze all positions before charging proportional fees, so knowing the true decay law offers no guarantee of optimality once fees apply.

## Mean outcomes per path

The one-way fee is 10 bp. Position size is the daily mean absolute holding. Turnover covers the entire path. Costs, net returns and utility are in bp per unit of notional over 20 days.

| Policy | Position size | Turnover | Cost | Net return | Utility | Known minus policy, 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| Known decay | 0.284 | 1.648 | 18.27 | 16.85 | 0.39 | 0 |
| Too fast | 0.190 | 1.595 | 17.48 | 8.80 | −1.12 | 1.51 [0.22, 2.80] |
| Too slow | 0.372 | 1.691 | 19.15 | 23.51 | −1.91 | 2.30 [0.96, 3.64] |
| Fixed | 0.267 | 0.534 | 6.12 | 18.98 | 7.22 | −6.84 [−8.94, −4.73] |

Under these assumptions, estimating decay too fast reduced utility. Lower turnover helped the fixed policy beat the known-decay policy. The table below reports the same paired utility differences and 95% intervals at other fees.

| One-way fee (bp) | Known minus fast | Known minus slow | Known minus fixed |
|---|---:|---:|---:|
| 0 | 2.03 [0.75, 3.32] | 1.87 [0.53, 3.21] | 4.30 [2.20, 6.41] |
| 5 | 1.77 [0.48, 3.06] | 2.08 [0.75, 3.42] | −1.27 [−3.37, 0.83] |
| 20 | 0.99 [−0.30, 2.28] | 2.73 [1.39, 4.07] | −17.98 [−20.10, −15.86] |

The loss from estimating decay too fast at 20 bp and the advantage of fixed holdings at 5 bp are uncertain. Intervals capture simulation sampling error only. The next test will include proportional fees in the optimization and recheck the fixed policy’s advantage. These paths provide no evidence about competitors, latency or actual fills.

## P6 interface and reproduction

`make_paths(seed=42, n=256)` returns daily conditional means, the 1/5/20-day cumulative matrix H, noisy cumulative forecasts and forecast noise covariance (7 bp)² HHᵀ + (3 bp)² I. This forecast noise is separate from the realized return shocks in the trading experiment. Run with Python 3 and NumPy. Three tests passed.

```sh
python -B -m unittest -v test_synthetic
python -B synthetic.py
```
