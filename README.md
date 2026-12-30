# P5 · Alpha Decay and Portfolio Choice

What happens to turnover and net utility when a trader misjudges how long a forecast will remain useful?

**Round two · 2026-12-30**

[Six historical response profiles and simulated cost-aware decisions](ROUND2.md) · [Research review](https://github.com/mengmeng12/alpha-research-inputs/blob/main/ROUND2_REVIEW.md)

**Simulated paths · 2026-12-29**

A fixed position outperformed the strategy with known decay at a 10 bp one-way fee. We optimized both policies at zero proportional fees and then held them fixed. The next test will include the fee in the optimization.

[Results and reproduction steps](RESULTS.md) · [Research plan](PLAN.md) · [Cross-project review](https://github.com/mengmeng12/alpha-research-inputs/blob/main/REVIEW.md)

[Data contract](https://github.com/mengmeng12/alpha-research-inputs/blob/main/CONTRACT.md) · [Study protocol](https://github.com/mengmeng12/alpha-research-inputs/blob/main/PROTOCOL.md) · [Research hub](https://github.com/mengmeng12/alpha-research-inputs)

## Run the tests

We used Python 3.13.5 with the versions in [requirements.txt](requirements.txt). The simulation runs without market data. P6 imports `synthetic.py` directly.

```sh
python -B -m unittest discover -v
```
