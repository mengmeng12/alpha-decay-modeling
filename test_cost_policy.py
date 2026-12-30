import unittest

import numpy as np

from cost_policy import paired, solve
from synthetic import DAYS, RHO, evaluate, make_paths, market, policy


class CostTests(unittest.TestCase):
    def test_forecast_continuity_and_independent_innovations(self):
        truth, H, y, cov, realized, risk = paired(n=1024)
        for old, new in zip(make_paths(n=1024), (truth, H, y, cov)):
            np.testing.assert_allclose(new, old)
        state, sim, benchmark = market(np.random.SeedSequence([42, 1]), 1024)
        np.testing.assert_allclose(risk, benchmark)
        np.testing.assert_allclose(realized - truth, sim - state @ (RHO[:, None] ** np.arange(DAYS)))
        self.assertLess(abs(np.corrcoef((y - truth @ H.T)[:, 0], (realized-truth)[:, 0])[0, 1]), .1)

    def test_zero_fee_and_zero_mean(self):
        state, _, risk = market(n=32)
        mu = state @ (RHO[:, None] ** np.arange(DAYS))
        for fixed in (False, True):
            np.testing.assert_allclose(solve(mu, risk, 0, fixed), policy(state, risk, fixed=fixed))
            np.testing.assert_allclose(solve(mu * 0, risk, 10, fixed), 0)
        self.assertTrue((solve(np.full_like(mu, .00009), risk, 10, fixed=True) == 0).all())

    def test_endogenous_fees_and_turnover(self):
        mu, _, _, _, _, risk = paired(n=128)
        last = np.inf
        for fee in (0, 5, 10, 20):
            w = solve(mu, risk, fee)
            turnover, _, _, u = evaluate(w, mu, risk, fee)
            self.assertTrue((turnover <= last + 1e-6).all())
            last = turnover
            for alt in (solve(mu, risk, 0), solve(mu, risk, fee, fixed=True), w * 0):
                self.assertTrue((u >= evaluate(alt, mu, risk, fee)[-1] - 1e-10).all())
