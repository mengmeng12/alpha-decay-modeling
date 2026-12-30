"""Cost-aware open-loop policies with independent shock and forecast streams."""
import numpy as np

from synthetic import CARRY, D, DAYS, GAMMA, IMPACT, RHO, SIGMA, evaluate, make_paths, market


def paired(seed=42, n=256):
    """Preserve the original P6 forecasts. Draw realized innovations independently."""
    truth, H, observed, cov = make_paths(seed, n)
    state, realized, risk = market(np.random.SeedSequence([seed, 1]), n)
    shocks = realized - state @ (RHO[:, None] ** np.arange(DAYS))
    return truth, H, observed, cov, truth + shocks, risk


def quadratic(risk):
    return GAMMA * risk + CARRY * np.eye(DAYS) + IMPACT * (D.T @ D)


def solve(mu, risk, fee_bp, fixed=False):
    """Minimize w'Qw/2 - mu'w + fee*|Dw|_1, rows are independent paths."""
    mu = np.asarray(mu, dtype=float)
    if (mu.ndim != 2 or mu.shape[1] != DAYS or not np.isfinite(mu).all()
            or not np.isfinite(fee_bp) or fee_bp < 0):
        raise ValueError("Invalid mean or fee")
    Q = quadratic(risk)
    np.linalg.cholesky(Q)
    fee = fee_bp / 10000
    if fixed:
        # Exactly one opening and closing trade for a constant holding.
        total = mu.sum(axis=1, keepdims=True)
        w = np.sign(total) * np.maximum(np.abs(total) - 2 * fee, 0) / Q.sum()
        return np.broadcast_to(w, mu.shape)
    inv = np.linalg.solve(Q, np.eye(DAYS))
    if fee == 0:
        return mu @ inv
    # Accelerated projected ascent on the box-constrained dual, with restarts.
    A = D @ inv @ D.T
    step = 1.0 / np.linalg.eigvalsh(A)[-1]
    matrix = np.eye(DAYS + 1) - step * A
    offset = step * (mu @ inv @ D.T)
    z = point = np.zeros_like(offset)
    for i in range(2000):
        updated = np.clip(point @ matrix + offset, -fee, fee)
        k = (i + 1) % 50
        point = updated + k / (k + 3) * (updated - z)
        z = updated
        if (i + 1) % 25 == 0:
            w = (mu - z @ D) @ inv
            trades = w @ D.T
            gap = (fee * np.abs(trades) - z * trades).sum(axis=1)
            if np.max(gap) <= 1e-10:
                if np.abs(z).max() > fee or np.abs(w @ Q - mu + z @ D).max() > 1e-12:
                    raise ArithmeticError("KKT residual")
                return w
    raise ArithmeticError(f"Dual gap {gap.max()} exceeds tolerance")


def interval(delta):
    mean = delta.mean()
    half = 1.96 * delta.std(ddof=1) / np.sqrt(len(delta))
    return f"{mean:.2f} [{mean-half:.2f}, {mean+half:.2f}]"


def report(seed=42, n=2048):
    truth, _, _, _, realized, risk = paired(seed, n)
    x = np.random.default_rng(seed).normal(size=(n, 2)) * SIGMA
    errors = np.random.default_rng([seed, 2]).normal(size=x.shape) * SIGMA
    basis = RHO[:, None] ** np.arange(DAYS)
    np.testing.assert_allclose(x @ basis, truth)
    for fee in (0, 5, 10, 20):
        known = solve(truth, risk, fee)
        const = solve(truth, risk, fee, fixed=True)
        fast = solve(x @ (basis**2), risk, fee)
        def score(name, w):
            turn, cost, net, utility = evaluate(w, realized, risk, fee)
            print(f"{name:10} {turn.mean():.3f} {cost.mean()*1e4:.2f} "
                  f"{net.mean()*1e4:.2f} {interval(utility*1e4)}")
            return utility * 1e4

        print("fee", fee, "policy turnover cost net utility (bp) with CI vs cash")
        oracle = score("known", known)
        print("known - fixed known", interval(oracle - score("fixedKnown", const)))
        print("known - fast", interval(oracle - score("fast", fast)))
        score("cash", np.zeros_like(truth))
        for scale in (0, 1, 2):
            print("noise", scale)
            estimate = (x + scale * errors) @ basis
            posterior = estimate / (1 + scale**2)
            raw = score("raw", solve(estimate, risk, fee))
            shrunk = score("shrunk", solve(posterior, risk, fee))
            fixed = score("fixed", solve(posterior, risk, fee, fixed=True))
            print("shrunk - raw", interval(shrunk - raw), "shrunk - fixed", interval(shrunk - fixed))


if __name__ == "__main__":
    report()
