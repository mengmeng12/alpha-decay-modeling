"""P5 synthetic experiments. No file access, I/O, or simulation on import."""
import numpy as np


RHO = np.array([0.45, 0.94])
SIGMA = np.array([0.001, 0.0006])
DAYS = 20


def make_paths(seed=42, n=256):
    """Return conditional log-return paths, cumulative map, estimates and noise covariance."""
    if n <= 0:
        raise ValueError("n must be positive")
    rng = np.random.default_rng(seed)
    state = rng.normal(size=(n, 2)) * SIGMA
    truth = state @ (RHO[:, None] ** np.arange(DAYS))
    H = (np.arange(DAYS) < np.array([1, 5, 20])[:, None]).astype(float)
    # Daily forecast errors shared across horizons plus an independent readout error.
    cov = 0.0007**2 * (H @ H.T) + 0.0003**2 * np.eye(3)
    observed = truth @ H.T + rng.multivariate_normal(np.zeros(3), cov, size=n)
    return truth, H, observed, cov


def market(seed=42, n=8192):
    """Independent paths, state observed once before day 1. Risk fixed across policies."""
    rng = np.random.default_rng(seed)
    state = rng.normal(size=(n, 2)) * SIGMA
    realized = rng.normal(scale=0.01, size=(n, DAYS))
    risk = 0.01**2 * np.eye(DAYS)
    t = np.arange(DAYS)
    for i, rho in enumerate(RHO):
        # Innovation k affects the next and all subsequent daily returns.
        lag = t[:, None] - t[None, :] - 1
        load = SIGMA[i] * np.sqrt(1 - rho**2) * np.where(lag >= 0, rho**lag, 0)
        realized += state[:, i, None] * rho**t + rng.normal(size=(n, DAYS)) @ load.T
        risk += load @ load.T
    return state, realized, risk


# Map holdings to opening, rebalances and liquidation. Fixed contract units.
D = np.diff(np.eye(DAYS), axis=0, prepend=np.zeros((1, DAYS)), append=np.zeros((1, DAYS)))
IMPACT, CARRY, GAMMA = 0.0002, 0.00005, 10


def policy(state, risk, rho=RHO, fixed=False):
    """Optimize expected quadratic utility at zero proportional fee; freeze for stress."""
    mean = state @ (rho[:, None] ** np.arange(DAYS))
    Q = GAMMA * risk + CARRY * np.eye(DAYS) + IMPACT * (D.T @ D)
    if fixed:
        return np.broadcast_to(mean.sum(axis=1, keepdims=True) / Q.sum(), mean.shape)
    return np.linalg.solve(Q, mean.T).T


def evaluate(w, realized, risk, fee_bp):
    """Per-path turnover, all trading and carry costs, net payoff, utility."""
    trade = w @ D.T
    turnover = np.abs(trade).sum(axis=1)
    costs = (fee_bp / 10000 * turnover + IMPACT / 2 * (trade**2).sum(axis=1)
             + CARRY / 2 * (w**2).sum(axis=1))
    net = (w * realized).sum(axis=1) - costs
    utility = net - GAMMA / 2 * ((w @ risk) * w).sum(axis=1)
    return turnover, costs, net, utility


def report():
    state, realized, risk = market()
    targets = {"known": policy(state, risk), "fast": policy(state, risk, RHO**2),
               "slow": policy(state, risk, np.sqrt(RHO)), "fixed": policy(state, risk, fixed=True)}
    print("fee policy mean_abs_position turnover cost_bp net_bp utility_bp loss_bp lo95 hi95")
    for fee in (0, 5, 10, 20):
        base = evaluate(targets["known"], realized, risk, fee)[-1]
        for name, w in targets.items():
            turnover, costs, net, utility = evaluate(w, realized, risk, fee)
            diff = (base - utility) * 10000
            avg = diff.mean()
            margin = 1.96 * diff.std(ddof=1) / np.sqrt(len(diff))
            print(f"{fee} {name} {np.abs(w).mean():.3f} {turnover.mean():.3f} "
                  f"{costs.mean()*10000:.2f} {net.mean()*10000:.2f} {utility.mean()*10000:.2f} "
                  f"{avg:.2f} {avg-margin:.2f} {avg+margin:.2f}")


if __name__ == "__main__":
    report()
