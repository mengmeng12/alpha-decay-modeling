import unittest

import numpy as np
from numpy.testing import assert_allclose

from synthetic import CARRY, DAYS, IMPACT, RHO, evaluate, make_paths, market, policy


class SyntheticChecks(unittest.TestCase):
    def test_contract(self):
        outputs = make_paths()
        truth, H, observed, cov = outputs
        self.assertEqual([x.shape for x in outputs], [(256, 20), (3, 20), (256, 3), (3, 3)])
        assert_allclose(truth @ H.T, truth.cumsum(axis=1)[:, [0, 4, 19]])
        self.assertTrue(np.linalg.eigvalsh(cov).min() > 0)
        assert_allclose(observed, make_paths(seed=42)[2])
        self.assertGreater(np.linalg.norm(observed - truth @ H.T), 0)

    def test_round_trip(self):
        w = np.ones((1, DAYS))
        turnover, costs, net, utility = evaluate(w, w * 0, np.zeros((DAYS, DAYS)), 10)
        assert_allclose(turnover, 2)
        assert_allclose(costs, 0.002 + IMPACT + CARRY * DAYS / 2)
        assert_allclose(net, -costs)
        assert_allclose(utility, net)

    def test_quadratic_optimum_and_cost_stress(self):
        state, y, risk = market(n=64)
        mean = state @ (RHO[:, None] ** np.arange(DAYS))
        assert_allclose(make_paths(n=64)[0], mean)
        w = policy(state, risk)
        optimal = evaluate(w, mean, risk, 0)[-1]
        for alt in [policy(state, risk, RHO**2), policy(state, risk, np.sqrt(RHO)),
                    policy(state, risk, fixed=True)]:
            self.assertTrue(np.all(optimal >= evaluate(alt, mean, risk, 0)[-1] - 1e-14))
        turnover, _, _, u0 = evaluate(w, y, risk, 0)
        assert_allclose(u0 - evaluate(w, y, risk, 10)[-1], turnover * 0.001)
