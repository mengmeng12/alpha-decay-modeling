# P5 · Alpha decay modeling

How much do errors in a forecast’s useful life change positions, turnover and net returns?

## First simulation

Simulate two AR(1) signals with fast and slow decay. Fix the seed, risk budget and starting position. On the same paths compare known decay, decay estimated too fast, decay estimated too slowly and a fixed holding. Include impact and holding costs. Report positions, turnover, net returns and risk-adjusted utility loss relative to the policy with known parameters. Treat a paired interval crossing zero as inconclusive.

## Information and trading speed

When competitors observe the same signal, do market makers update quotes sooner? Vary signal strength, repricing speed and order latency separately. Hold the endpoint fixed and compare segment returns with the cumulative response. An unchanged total with earlier gains supports faster price discovery. If zero-latency execution already loses money, trading faster cannot fully explain the loss. Test long-run deterioration across market eras separately.

## Interfaces and scope

- Give P6 cumulative expected log returns over 1, 5 and 20 trading days from a common origin in decimal units, daily conditional means, an aggregation matrix and forecast noise covariance.
- Use P4’s initial monthly forecasts only for monthly diagnostics. Multi-horizon forecasts require the security key, model version, training cutoff, decision and availability timestamps, entry, exit, label maturity and uncertainty.
- P2 supplies one-way cost estimates in bp available at decision time. For equity portfolios, charge absolute traded notional relative to drifted holdings. Record size, frequency and latency. Store realized costs separately.

Use 1990–2009 for historical development and reserve the previously seen 2010–2017 period for review. Train only on mature labels and exclude targets crossing boundaries. Keep 2018–2025 sealed and exclude 2026 from tuning.
