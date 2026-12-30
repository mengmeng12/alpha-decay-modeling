import unittest

import numpy as np

from decay_profile import H, LENGTH, recover, spread


class ProfileTests(unittest.TestCase):
    def test_gross_ratio(self):
        cumulative = np.array([[.10, -.01, .089, .089, .089, .089, .089]])
        np.testing.assert_allclose(recover(cumulative), [[.1, -.1, .1, 0, 0, 0, 0]], atol=1e-15)
        np.testing.assert_allclose(np.cumprod(1 + recover(cumulative), axis=1), 1 + cumulative)

    def test_missing_held_label_never_changes_membership(self):
        x = np.arange(10)[:, None]
        y = np.arange(10.)[:, None] * np.ones((1, len(H))) / 100
        y[5] = np.nan
        np.testing.assert_allclose(spread(x, y), [800 / LENGTH])
        y[-1] = np.nan
        self.assertIsNone(spread(x, y))
