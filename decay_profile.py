"""Descriptive segment diagnostics on the verified local development release."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

FACTORS = ["F01", "F02", "F10", "F15", "F23", "F91"]
H = np.array([1, 2, 5, 10, 20, 40, 60])
LENGTH = np.diff(H, prepend=0)


def recover(cumulative):
    gross = 1.0 + cumulative
    prior = np.column_stack([np.ones(len(gross)), gross[:, :-1]])
    if np.any(prior <= 0):
        raise ValueError("Invalid gross return denominator")
    return gross / prior - 1


def spread(x, y):
    """Use only ex ante scores for basket selection. Missing held observations void the month."""
    ranks = pd.DataFrame(x).rank().to_numpy()
    k = len(x) // 5
    low, high = ranks <= k, ranks > len(x) - k
    if not (low.any(axis=0) & high.any(axis=0)).all():
        return None
    if not np.isfinite(y[(low | high).any(axis=1)]).all():
        return None
    def group(mask):
        return mask.T @ np.nan_to_num(y) / mask.sum(axis=0)[:, None]
    return (group(high) - group(low)) * 10000 / LENGTH


def correlations(x, y):
    def centered_rank(z):
        r = pd.DataFrame(z).rank().to_numpy()
        r -= r.mean(axis=0)
        norm = np.linalg.norm(r, axis=0)
        if (norm == 0).any():
            raise ValueError("Constant ranks")
        return r / norm
    return centered_rank(x).T @ centered_rank(y)


def panel():
    root = Path(__file__).resolve().parents[1] / "alpha-research-inputs"
    sys.path.insert(0, str(root))
    import inputs
    folder = root / "runs" / "dev_v1"
    meta = json.loads((folder / "manifest.json").read_text())
    if meta["cutoff"] != "2009-12-31" or meta["version"] != "dev_v1":
        raise ValueError("Wrong sample")
    inputs.verify(folder)
    x, y = (pd.read_parquet(folder / name) for name in inputs.FILES)
    y = y[y.horizon != "M"]
    if not y.groupby(inputs.KEY).entry.nunique().eq(1).all():
        raise ValueError("Mismatched entries")
    labels = y.pivot(index=inputs.KEY, columns="horizon", values="forward_return")[list(map(str, H))]
    scores = x.set_index(inputs.KEY)[FACTORS]
    return scores.join(labels, validate="one_to_one")


def blocks(spreads, seed=42):
    """Moving blocks on scheduled months, retaining missing observations."""
    rng = np.random.default_rng(seed)
    n = len(spreads)
    starts = rng.integers(0, n - 5, (2000, (n + 5) // 6))
    ix = (starts[:, :, None] + np.arange(6)).reshape(2000, -1)[:, :n]
    delta = spreads[:, :, 0] - spreads[:, :, -1]
    return np.percentile(np.nanmean(delta[ix], axis=1), [2.5, 97.5], axis=0).T


def report():
    frame = panel()
    dates = frame.groupby(level="date")
    ic = np.full((len(dates), len(FACTORS), len(H)), np.nan)
    spreads = np.full_like(ic, np.nan)
    eligible = paired = 0
    for i, (_, month) in enumerate(dates):
        sample = month.dropna(subset=FACTORS)
        x = sample[FACTORS].to_numpy()
        y = recover(sample[list(map(str, H))].to_numpy())
        ok = np.isfinite(y).all(axis=1)
        eligible += len(x)
        paired += ok.sum()
        if ok.sum() >= 100:
            ic[i] = correlations(x[ok], y[ok])
            diagnostic = spread(x, y)
            if diagnostic is not None:
                spreads[i] = diagnostic
    print("all, eligible, paired", len(frame), eligible, paired)
    for label, a in (("IC", ic), ("Spread", spreads)):
        print(label, "months", np.isfinite(a[:, 0, 0]).sum())
        for name, row in zip(FACTORS, np.nanmean(a, axis=0)):
            print(name, row.round(5 if label == "IC" else 2))
    print("Spread day 1 minus days 41-60 CI", blocks(spreads).round(2))


if __name__ == "__main__":
    report()
